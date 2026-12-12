#!/usr/bin/env python3
"""四种时序数据库的本地 Mock HTTP 服务（仅用于技能自测，不连任何真实库）。

按官方文档核对过的真实返回格式实现：
  - IoTDB REST V2 : POST /iotdb/rest/v2/query        -> {expressions, timestamps, values}
  - InfluxDB 2.x  : POST /influxdb/api/v2/query       -> annotated CSV (#group/#datatype/#default + 表头)
  - TDengine 3.x  : POST /tdengine/rest/sql/<db>      -> {code, desc, column_meta, data, rows}
  - TimescaleDB   : POST /timescale/query             -> 普通行集 {columns, rows}（模拟 PG 驱动返回）

数据：3 台泵 × 2 指标（temperature/pressure）× 最近 24h、5 分钟间隔，固定随机种子，可复现。
所有数据均为合成值。

用法：
    from mock_tsdb_server import start_mock_server
    base, httpd, thread = start_mock_server()   # base 如 http://127.0.0.1:54321
    ... 测试 ...
    httpd.shutdown()
"""

import json
import math
import random
import re
import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

# ---------------- 合成数据 ----------------

DEVICES = ["pump01", "pump02", "pump03"]
FIELDS = {"temperature": ("°C", 55.0, 6.0), "pressure": ("kPa", 320.0, 18.0)}  # (单位, 基准, 波动)
POINTS = 289  # 24h / 5min + 1
STEP_MIN = 5


def _seed_data():
    rng = random.Random(20261212)
    end = datetime(2026, 12, 12, 0, 0, 0, tzinfo=timezone.utc)
    start = end - timedelta(minutes=STEP_MIN * (POINTS - 1))
    data = {}  # (device, field) -> list[(timestamp_ms, value)]
    for dev in DEVICES:
        di = DEVICES.index(dev)
        for field, (unit, base, amp) in FIELDS.items():
            series = []
            for i in range(POINTS):
                    # 让不同泵有不同基准、带一点正弦波动和噪声
                    t = start + timedelta(minutes=STEP_MIN * i)
                    wave = math.sin(i / 12.0 + di) * amp * 0.5
                    noise = rng.gauss(0, amp * 0.15)
                    val = round(base + di * (amp * 0.8) + wave + noise, 3)
                    series.append((int(t.timestamp() * 1000), val))
            data[(dev, field)] = series
    return data, start, end


DATA, DATA_START, DATA_END = _seed_data()


def _downsample(series, bucket_min):
    """按 bucket_min 分桶取均值，返回 [(桶起始ms, avg)]。"""
    out = []
    bs = bucket_min * 60 * 1000
    cur_bucket, vals = None, []
    for ts, v in series:
        b = (ts // bs) * bs
        if b != cur_bucket:
            if vals is not None and vals:
                out.append((cur_bucket, round(sum(vals) / len(vals), 3)))
            cur_bucket, vals = b, [v]
        else:
            vals.append(v)
    if vals:
        out.append((cur_bucket, round(sum(vals) / len(vals), 3)))
    return out


def _parse_bucket_min(sql, default=5):
    m = re.search(r"(\d+)\s*m\s*\)", sql, flags=re.IGNORECASE)  # GROUP BY(...,5m) / INTERVAL(5m)
    if not m:
        m = re.search(r"every:\s*(\d+)m", sql, flags=re.IGNORECASE)  # Flux aggregateWindow(every:5m)
    if not m:
        m = re.search(r"time_bucket\(\s*'(\d+)\s*minutes?'", sql, flags=re.IGNORECASE)
    return int(m.group(1)) if m else default


def _device_in(sql):
    for d in DEVICES:
        if d in sql:
            return d
    return DEVICES[0]


def _field_in(sql):
    for f in FIELDS:
        if f in sql.lower():
            return f
    return "temperature"


def _is_metadata(sql):
    return bool(re.search(r"\b(show|describe|desc)\b", sql, flags=re.IGNORECASE))


def _is_latest(sql):
    return bool(re.search(r"\blast\b|last\(\)|last_row|order\s+by.*limit\s+1", sql, flags=re.IGNORECASE))


def _is_downsample(sql):
    return bool(re.search(r"group\s+by|interval\s*\(|aggregatewindow|time_bucket", sql, flags=re.IGNORECASE))


def _wants_fill(sql):
    return bool(re.search(r"\bfill\b", sql, flags=re.IGNORECASE))


ROW_LIMIT = 5000  # 模拟服务端行数上限


# ---------------- IoTDB ----------------

def handle_iotdb(sql):
    code = strip(sql)
    if _is_metadata(code):
        if "device" in code.lower():
            return 200, {
                "expressions": None,
                "column_names": ["device"],
                "timestamps": None,
                "values": [[f"root.demo.plantA.line1.{d}" for d in DEVICES]],
            }
        return 200, {
            "expressions": None,
            "column_names": ["timeseries", "dataType"],
            "timestamps": None,
            "values": [
                [f"root.demo.plantA.line1.{d}.{f}" for d in DEVICES for f in FIELDS],
                ["FLOAT"] * (len(DEVICES) * len(FIELDS)),
            ],
        }

    dev = _device_in(code)
    field = _field_in(code)
    series = DATA[(dev, field)]
    if _is_latest(code):
        ts, val = series[-1]
        return 200, {
            "expressions": [f"root.demo.plantA.line1.{dev}.{field}"],
            "column_names": None,
            "timestamps": [ts],
            "values": [[val]],
        }
    if _is_downsample(code):
        bucket = _parse_bucket_min(code)
        rows = _downsample(series, bucket)
        if len(rows) > ROW_LIMIT:
            return 411, {"code": 411, "message": "row limit exceeded"}
        return 200, {
            "expressions": [f"avg({field})"],
            "column_names": None,
            "timestamps": [r[0] for r in rows],
            "values": [[r[1] for r in rows]],
        }
    # 原始点
    rows = series[:ROW_LIMIT]
    filler = None
    if _wants_fill(code):
        filler = rows[0][1] if rows else None
    return 200, {
        "expressions": [f"root.demo.plantA.line1.{dev}.{field}"],
        "column_names": None,
        "timestamps": [r[0] for r in rows],
        "values": [[r[1] for r in rows]],
    }


# ---------------- InfluxDB ----------------

def handle_influx(flux):
    code = strip(flux)
    dev = _device_in(code)
    field = _field_in(code)
    series = DATA[(dev, field)]
    if _is_latest(code):
        ts, val = series[-1]
        rows = [(ts, val)]
        datatype = "double"
    elif _is_downsample(code):
        bucket = _parse_bucket_min(code)
        rows = _downsample(series, bucket)
        datatype = "double"
    else:
        rows = series[:ROW_LIMIT]
        datatype = "double"
    start_iso = datetime.fromtimestamp(DATA_START.timestamp(), tz=timezone.utc).isoformat().replace("+00:00", "Z")
    stop_iso = datetime.fromtimestamp(DATA_END.timestamp(), tz=timezone.utc).isoformat().replace("+00:00", "Z")
    lines = [
        "#group,false,false,true,true,false,false,true,true,true",
        f"#datatype,string,long,dateTime:RFC3339,dateTime:RFC3339,dateTime:RFC3339,{datatype},string,string,string",
        "#default,_result,,,,,,,,",
        ",result,table,_start,_stop,_time,_value,_field,_measurement,device",
    ]
    for i, (ts_ms, val) in enumerate(rows):
        t_iso = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).isoformat().replace("+00:00", "Z")
        lines.append(f",_result,0,{start_iso},{stop_iso},{t_iso},{val},{field},pump,{dev}")
    return 200, "\n".join(lines)


# ---------------- TDengine ----------------

def handle_tdengine(sql):
    code = strip(sql)
    dev = _device_in(code)
    field = "current" if "current" in code.lower() else ("voltage" if "voltage" in code.lower() else _field_in(code))
    # 把 current/voltage 映射到已有合成字段
    mapped = "temperature" if field in ("current", "temperature") else "pressure"
    series = DATA[(dev, mapped)]
    if _is_latest(code):
        ts, val = series[-1]
        return 200, {
            "code": 0, "desc": "succ",
            "column_meta": [["ts", 9, 8], [field, 6, 4]],
            "data": [[datetime.fromtimestamp(ts / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3], val]],
            "rows": 1,
        }
    if _is_downsample(code):
        bucket = _parse_bucket_min(code)
        rows = _downsample(series, bucket)
        # _wstart 伪列 + 聚合列
        data = [
            [datetime.fromtimestamp(r[0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3], r[1]]
            for r in rows
        ]
        return 200, {
            "code": 0, "desc": "succ",
            "column_meta": [["_wstart", 9, 8], [f"avg({field})", 6, 4]],
            "data": data, "rows": len(data),
        }
    rows = series[:ROW_LIMIT]
    return 200, {
        "code": 0, "desc": "succ",
        "column_meta": [["ts", 9, 8], [field, 6, 4]],
        "data": [[datetime.fromtimestamp(ts / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3], v] for ts, v in rows],
        "rows": len(rows),
    }


# ---------------- TimescaleDB ----------------

def handle_timescale(sql):
    code = strip(sql)
    dev = _device_in(code)
    field = _field_in(code)
    series = DATA[(dev, field)]
    if _is_latest(code):
        ts, val = series[-1]
        cols = ["time", field]
        rows = [[datetime.fromtimestamp(ts / 1000, tz=timezone.utc).isoformat().replace("+00:00", "Z"), val]]
        return 200, {"columns": cols, "rows": rows, "rowcount": 1}
    if _is_downsample(code):
        bucket = _parse_bucket_min(code)
        agg = _downsample(series, bucket)
        cols = ["five_min" if "five_min" in code else "bucket", f"avg_{field}"]
        rows = [
            [datetime.fromtimestamp(r[0] / 1000, tz=timezone.utc).isoformat().replace("+00:00", "Z"), r[1]]
            for r in agg
        ]
        return 200, {"columns": cols, "rows": rows, "rowcount": len(rows)}
    rows = [
        [datetime.fromtimestamp(ts / 1000, tz=timezone.utc).isoformat().replace("+00:00", "Z"), v]
        for ts, v in series[:ROW_LIMIT]
    ]
    return 200, {"columns": ["time", field], "rows": rows, "rowcount": len(rows)}


# ---------------- HTTP 层 ----------------

def strip(sql):
    return sql.strip()


class MockHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # 静默，测试输出更干净

    def _read_body(self):
        n = int(self.headers.get("Content-Length", 0))
        return self.rfile.read(n).decode("utf-8", "replace")

    def _send(self, status, payload, is_json=True):
        body = (json.dumps(payload, ensure_ascii=False) if is_json else payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8" if is_json else "text/csv; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.rstrip("/").endswith("/ping"):
            self._send(200, {"code": 200, "message": "SUCCESS_STATUS"})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        body = self._read_body()
        # IoTDB: body 是 {"sql": "..."}，走 SQL
        if path == "/iotdb/rest/v2/query":
            if not self.headers.get("Authorization"):
                return self._send(401, {"code": 603, "message": "UNINITIALIZED_AUTH_ERROR"})
            try:
                sql = json.loads(body).get("sql", "")
            except Exception:
                sql = body
            status, payload = handle_iotdb(sql)
            return self._send(status, payload)
        # InfluxDB: body 是 Flux 脚本
        if path == "/influxdb/api/v2/query":
            if not self.headers.get("Authorization", "").startswith("Token"):
                return self._send(401, {"error": "missing token"})
            status, payload = handle_influx(body)
            return self._send(status, payload, is_json=False)
        # TDengine: body 是 SQL，路径带 db
        if path.startswith("/tdengine/rest/sql"):
            if not self.headers.get("Authorization"):
                return self._send(401, {"code": 401, "desc": "unauthorized"})
            status, payload = handle_tdengine(body)
            return self._send(status, payload)
        # TimescaleDB: body 是 {"sql": "..."}
        if path == "/timescale/query":
            try:
                sql = json.loads(body).get("sql", "")
            except Exception:
                sql = body
            status, payload = handle_timescale(sql)
            return self._send(status, payload)
        self._send(404, {"error": "not found", "path": path})


def start_mock_server(host="127.0.0.1", port=0):
    """启动 mock 服务，返回 (base_url, httpd, thread)。port=0 表示随机端口。"""
    httpd = ThreadingHTTPServer((host, port), MockHandler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    base = f"http://{host}:{httpd.server_port}"
    return base, httpd, thread


if __name__ == "__main__":
    base, httpd, _ = start_mock_server(port=18080)
    print(f"Mock TSDB server listening at {base}")
    print("Endpoints: /iotdb/rest/v2/query  /influxdb/api/v2/query  /tdengine/rest/sql/<db>  /timescale/query")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        httpd.shutdown()
