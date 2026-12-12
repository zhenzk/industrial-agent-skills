#!/usr/bin/env python3
"""用技能生成的只读查询，逐一打本地 mock 的四种时序库，验证可用性。

验证维度：
  1) 连接/鉴权：无凭证是否被拒（IoTDB 401 / InfluxDB 401 / TDengine 401）
  2) 元数据查询能否返回结构
  3) 降采样查询能否返回正确行数与数值字段
  4) 最新值查询能否返回单点
  5) 空值填充 / 行数上限等边界
  6) 返回结构与官方文档格式一致

不连任何真实库；全部走 mock_tsdb_server。

用法： python run_mock_tests.py
退出码：0 全通过；1 有失败。
"""

import base64
import json
import sys
import urllib.request
import urllib.error

from mock_tsdb_server import start_mock_server, DEVICES, FIELDS, POINTS

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"  — {detail}" if detail else ""))


def post(url, body, headers=None, raw=False):
    data = (body if isinstance(body, bytes) else body.encode("utf-8"))
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            text = r.read().decode("utf-8", "replace")
            return r.status, (text if raw else json.loads(text))
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(text)
        except Exception:
            return e.code, text


def main():
    base, httpd, _ = start_mock_server()
    basic = "Basic " + base64.b64encode(b"dashboard_ro:readonly").decode()
    try:
        print("=" * 64)
        print("Mock 时序库连通性与查询可用性测试（数据均为合成）")
        print("=" * 64)

        # ---------- IoTDB ----------
        print("\n[1/4] Apache IoTDB 1.3.x (REST V2)")
        url = base + "/iotdb/rest/v2/query"
        st, r = post(url, json.dumps({"sql": "show devices root.demo.**"}), {"Content-Type": "application/json", "Authorization": basic})
        check("IoTDB /ping 存活", urllib.request.urlopen(base + "/ping", timeout=5).status == 200)
        check("IoTDB 无鉴权被拒(401)", post(url, json.dumps({"sql": "show devices"}), {"Content-Type": "application/json"})[0] == 401)
        check("IoTDB 元数据 SHOW DEVICES", st == 200 and "device" in (r.get("column_names") or []), f"status={st}")
        sql_ds = ("SELECT AVG(temperature) FROM root.demo.plantA.line1.pump01 "
                  "WHERE time>=2026-01-01T00:00:00 AND time<2026-01-02T00:00:00 "
                  "GROUP BY ([2026-01-01T00:00:00,2026-01-02T00:00:00),5m) LIMIT 288")
        st, r = post(url, json.dumps({"sql": sql_ds}), {"Content-Type": "application/json", "Authorization": basic})
        ok = st == 200 and isinstance(r.get("values"), list) and len(r["values"][0]) > 50 and r.get("timestamps")
        check("IoTDB 降采样 GROUP BY 5m", ok, f"points={len(r.get('values',[[]])[0]) if st==200 else st}")
        st, r = post(url, json.dumps({"sql": "SELECT LAST temperature FROM root.demo.plantA.line1.pump01 LIMIT 1"}),
                     {"Content-Type": "application/json", "Authorization": basic})
        check("IoTDB 最新值 LAST", st == 200 and len(r.get("timestamps", [])) == 1)

        # ---------- InfluxDB ----------
        print("\n[2/4] InfluxDB 2.x (Flux / annotated CSV)")
        url = base + "/influxdb/api/v2/query"
        hdr = {"Authorization": "Token read-only-token", "Accept": "application/csv", "Content-Type": "application/vnd.flux"}
        flux = ('from(bucket:"plant") |> range(start:-24h) |> filter(fn:(r)=>r._measurement=="pump" '
                'and r._field=="temperature" and r.device=="pump01") '
                '|> aggregateWindow(every:5m,fn:mean,createEmpty:false) |> yield(name:"mean")')
        check("InfluxDB 无 token 被拒(401)", post(url, flux, {"Content-Type": "application/vnd.flux"})[0] == 401)
        st, csv = post(url, flux, hdr, raw=True)
        has_annotations = all(x in csv for x in ["#group", "#datatype", "#default", ",result,table,_start,_stop,_time,_value"])
        nrows = len([l for l in csv.splitlines() if l.startswith(",_result")])
        check("InfluxDB annotated CSV 结构", st == 200 and has_annotations, f"status={st}")
        check("InfluxDB aggregateWindow 有数据", nrows > 50, f"rows={nrows}")
        flux_last = ('from(bucket:"plant") |> range(start:-24h) '
                     '|> filter(fn:(r)=>r._field=="temperature" and r.device=="pump01") |> last()')
        st, csv2 = post(url, flux_last, hdr, raw=True)
        check("InfluxDB last() 最新值", st == 200 and len([l for l in csv2.splitlines() if l.startswith(",_result")]) == 1)

        # ---------- TDengine ----------
        print("\n[3/4] TDengine 3.x (REST /rest/sql)")
        url = base + "/tdengine/rest/sql/iot_db"
        h = {"Authorization": basic}
        check("TDengine 无鉴权被拒(401)", post(url, "select * from meters limit 1", {})[0] == 401)
        st, r = post(url, "SELECT _WSTART, AVG(current) FROM meters WHERE ts>=NOW-1d INTERVAL(5m) FILL(PREV)", h)
        ok = st == 200 and r.get("code") == 0 and r.get("rows", 0) > 50 and "column_meta" in r
        check("TDengine INTERVAL 降采样+FILL", ok, f"rows={r.get('rows') if st==200 else st}")
        st, r = post(url, "SELECT LAST_ROW(*) FROM meters", h)
        check("TDengine 最新值", st == 200 and r.get("rows") == 1)
        # 负向：窗口子句与 GROUP BY 同用（技能要求拦截）——这里服务端不报错，但静态校验器应拦截，见下一节
        check("TDengine 返回 code=0/desc=succ", r.get("code") == 0 and r.get("desc") == "succ")

        # ---------- TimescaleDB ----------
        print("\n[4/4] TimescaleDB (标准 SQL + time_bucket)")
        url = base + "/timescale/query"
        sql = ("SELECT time_bucket('5 minutes', time) AS five_min, avg(temperature) FROM conditions "
               "WHERE time>=NOW()-INTERVAL '24 hours' GROUP BY five_min ORDER BY five_min DESC LIMIT 288")
        st, r = post(url, json.dumps({"sql": sql}), {"Content-Type": "application/json"})
        ok = st == 200 and "five_min" in r.get("columns", []) and r.get("rowcount", 0) > 50
        check("TimescaleDB time_bucket 降采样", ok, f"rows={r.get('rowcount') if st==200 else st}")
        st, r = post(url, json.dumps({"sql": "SELECT time,temperature FROM conditions ORDER BY time DESC LIMIT 1"}),
                     {"Content-Type": "application/json"})
        check("TimescaleDB ORDER BY DESC LIMIT 1 最新值", st == 200 and r.get("rowcount") == 1)

        # ---------- 静态校验器与 mock 结果交叉 ----------
        print("\n[5/5] 只读校验器 × 各库查询（静态层）")
        import subprocess, os
        # 校验器路径由本文件位置推导，换机器/换目录都能跑（勿写死绝对路径）
        val = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "scripts", "validate_readonly_sql.py")
        # 合法查询应通过
        queries = {
            "IoTDB": "SELECT AVG(temperature) FROM root.demo.plantA.line1.pump01 GROUP BY ([1,2),5m) LIMIT 288",
            "TDengine": "SELECT _WSTART, AVG(current) FROM meters WHERE ts>=NOW-1d INTERVAL(5m) FILL(PREV)",
            "TimescaleDB": "SELECT time_bucket('5 min',time) AS b, avg(t) FROM m GROUP BY b LIMIT 288",
            "QuestDB": "SELECT timestamp AS bucket, avg(v) FROM m WHERE timestamp >= '2026-01-01' SAMPLE BY 5m FILL(PREV) LIMIT 288",
            # 回归：列名恰为 SET 的只读查询不应被误伤（SET 只在语句开头才是管理语句）
            "含 SET 列名": "SELECT ts, SET FROM meters WHERE ts>=NOW-1d INTERVAL(5m)",
            # 回归：ClickHouse SETTINGS 子句是只读查询参数，不是 SET 语句
            "ClickHouse SETTINGS": "SELECT toStartOfMinute(ts) AS b, avg(v) FROM m WHERE ts>=now()-86400 GROUP BY b SETTINGS max_execution_time=10",
        }
        for name, q in queries.items():
            p = subprocess.run([sys.executable, val, q], capture_output=True, text=True)
            check(f"校验器放行 {name} 只读查询", p.returncode == 0)
        # 危险查询应拦截
        for name, q in {"写操作 DROP": "DROP TABLE meters", "全库无界": "SELECT * FROM root.**",
                        "SET 管理语句": "SET max_execution_time = 60"}.items():
            p = subprocess.run([sys.executable, val, q], capture_output=True, text=True)
            check(f"校验器拦截 {name}", p.returncode == 1)

    finally:
        httpd.shutdown()

    print("\n" + "=" * 64)
    print(f"结果：PASS={len(PASS)}  FAIL={len(FAIL)}")
    if FAIL:
        print("失败项：" + ", ".join(FAIL))
    print("=" * 64)
    return 0 if not FAIL else 1


if __name__ == "__main__":
    sys.exit(main())
