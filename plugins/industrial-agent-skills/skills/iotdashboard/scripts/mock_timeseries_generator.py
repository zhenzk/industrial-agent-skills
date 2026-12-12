#!/usr/bin/env python3
"""生成模拟时序数据（数据源无关），用于看板原型（不连接任何真实数据库）。

用法示例：
    python mock_timeseries_generator.py --devices 3 --hours 24 --interval 5m --out data/mock_timeseries.csv
    python mock_timeseries_generator.py --paths root.plant.line1.pump01 --measurements temperature,pressure
    python mock_timeseries_generator.py --scenario coldstore   # 冷库：温度 2–6℃、湿度 70–90%
    python mock_timeseries_generator.py --scenario fermenter   # 发酵罐：温度 40–45℃、pH 4.0–4.6
    python mock_timeseries_generator.py --scenario pump        # 泵组：温度 30–45℃、压力 0.2–0.6MPa、振动

输出为一个 CSV，列为：
    time,path,measurement,value,unit
其中 path/measurement 采用 IoTDB 风格命名（root.xxx）作示例；换其他库时把它们
映射到对应的 measurement/tag/表名即可，数据服务层不变。
便于原型页面直接读取；数据全部为合成值，不含任何真实采样。
"""

import argparse
import csv
import math
import random
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

_INTERVAL_RE = re.compile(r"^(\d+)(s|m|h|d)$")
_INTERVAL_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400}

# 常见测点的默认单位与基准值（仅用于让模拟数据"看起来合理"）
DEFAULT_PROFILE = {
    "temperature": {"unit": "°C", "base": 32.0, "amp": 4.0, "noise": 0.6},
    "pressure": {"unit": "kPa", "base": 820.0, "amp": 40.0, "noise": 6.0},
    "vibration": {"unit": "mm/s", "base": 1.2, "amp": 0.5, "noise": 0.15},
    "current": {"unit": "A", "base": 12.0, "amp": 2.0, "noise": 0.4},
    "status": {"unit": "bool", "base": 1.0, "amp": 0.0, "noise": 0.0},
}

# 场景预设：数值区间贴合真实工艺口径，做原型时不用再手工调量程。
# min/max 为硬钳制区间，生成值不会越界（超限演示请另行构造，不要靠随机漂移）。
SCENARIOS = {
    "coldstore": {
        "paths": "root.factory.coldstore.cold01,root.factory.coldstore.cold02,root.factory.coldstore.cold03",
        "measurements": "temperature,humidity",
        "profiles": {
            "temperature": {"unit": "°C", "base": 4.0, "amp": 0.8, "noise": 0.15, "min": 2.0, "max": 6.0},
            "humidity": {"unit": "%RH", "base": 80.0, "amp": 5.0, "noise": 1.5, "min": 70.0, "max": 90.0},
        },
    },
    "fermenter": {
        "paths": "root.factory.fermenter.tank01,root.factory.fermenter.tank02",
        "measurements": "temperature,ph",
        "profiles": {
            "temperature": {"unit": "°C", "base": 42.5, "amp": 1.0, "noise": 0.2, "min": 40.0, "max": 45.0},
            "ph": {"unit": "pH", "base": 4.3, "amp": 0.15, "noise": 0.03, "min": 4.0, "max": 4.6},
        },
    },
    "pump": {
        "paths": "root.plant.line1.pump01,root.plant.line1.pump02",
        "measurements": "temperature,pressure,vibration",
        "profiles": {
            "temperature": {"unit": "°C", "base": 37.5, "amp": 3.5, "noise": 0.5, "min": 30.0, "max": 45.0},
            "pressure": {"unit": "MPa", "base": 0.4, "amp": 0.08, "noise": 0.015, "min": 0.2, "max": 0.6},
            "vibration": {"unit": "mm/s", "base": 2.5, "amp": 1.0, "noise": 0.3, "min": 0.5, "max": 5.0},
        },
    },
}


def parse_interval(text: str) -> int:
    """把 '5m' / '30s' / '1h' 解析为秒数。"""
    match = _INTERVAL_RE.match(text.strip().lower())
    if not match:
        raise argparse.ArgumentTypeError(
            f"无法识别的时间间隔：{text!r}，请用 30s / 5m / 1h / 1d 形式"
        )
    value, unit = int(match.group(1)), match.group(2)
    if value <= 0:
        raise argparse.ArgumentTypeError("时间间隔必须为正")
    return value * _INTERVAL_SECONDS[unit]


def profile_for(measurement: str, scenario_profiles=None) -> dict:
    if scenario_profiles and measurement.lower() in scenario_profiles:
        return scenario_profiles[measurement.lower()]
    return DEFAULT_PROFILE.get(measurement.lower(), {"unit": "value", "base": 50.0, "amp": 10.0, "noise": 1.0})


def generate(rows_out, paths, measurements, start, seconds, step, seed, drop_rate, scenario_profiles=None):
    rng = random.Random(seed)
    steps = int(seconds // step) + 1
    for path in paths:
        for measurement in measurements:
            prof = profile_for(measurement, scenario_profiles)
            for i in range(steps):
                if drop_rate and rng.random() < drop_rate:
                    continue  # 模拟缺测，便于验证 FILL / 空值提示
                ts = start + timedelta(seconds=i * step)
                phase = i * step / max(seconds, 1)
                if measurement.lower() == "status":
                    value = 1 if (i // max(1, steps // 6)) % 2 == 0 else 0
                else:
                    wave = prof["amp"] * math.sin(2 * math.pi * phase * 3)
                    drift = prof["amp"] * 0.15 * phase
                    value = prof["base"] + wave + drift + rng.gauss(0, prof["noise"])
                    if "min" in prof:
                        value = max(prof["min"], value)
                    if "max" in prof:
                        value = min(prof["max"], value)
                    value = round(value, 3)
                rows_out.writerow(
                    [
                        ts.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        path,
                        measurement,
                        value,
                        prof["unit"],
                    ]
                )


def main():
    parser = argparse.ArgumentParser(description="生成模拟 IoTDB 时序数据（合成，非真实）")
    parser.add_argument("--scenario", choices=sorted(SCENARIOS), default=None,
                        help="场景预设：coldstore 冷库(2–6℃) / fermenter 发酵罐(40–45℃,pH) / "
                             "pump 泵组(温度/压力MPa/振动)；不带则保持原默认行为。"
                             "显式给的 --paths/--measurements 优先于预设")
    parser.add_argument("--paths", default=None,
                        help="逗号分隔的树模型设备路径（示例值，按需替换）")
    parser.add_argument("--measurements", default=None,
                        help="逗号分隔的测点名称")
    parser.add_argument("--devices", type=int, default=0,
                        help="若 >0，则在 --paths 基础上自动扩展出 N 个 pumpNN 设备")
    parser.add_argument("--hours", type=float, default=24.0, help="回溯小时数")
    parser.add_argument("--interval", type=parse_interval, default=300, help="采样间隔，如 30s/5m/1h")
    parser.add_argument("--drop-rate", type=float, default=0.02, help="模拟缺测比例 0~1")
    parser.add_argument("--seed", type=int, default=42, help="随机种子，保证可复现")
    parser.add_argument("--out", default="mock_timeseries.csv", help="输出 CSV 路径")
    args = parser.parse_args()

    scenario = SCENARIOS.get(args.scenario) if args.scenario else None
    paths_arg = args.paths or (scenario["paths"] if scenario else
                               "root.plant.line1.pump01,root.plant.line1.pump02")
    measurements_arg = args.measurements or (scenario["measurements"] if scenario else
                                             "temperature,pressure")
    paths = [p.strip() for p in paths_arg.split(",") if p.strip()]
    if args.devices > 0:
        parent = paths[0].rsplit(".", 1)[0] if "." in paths[0] else "root.plant.line1"
        paths = [f"{parent}.pump{idx:02d}" for idx in range(1, args.devices + 1)]
    measurements = [m.strip() for m in measurements_arg.split(",") if m.strip()]

    out_path = Path(args.out)
    if out_path.parent and not out_path.parent.exists():
        out_path.parent.mkdir(parents=True, exist_ok=True)

    start = datetime.now(timezone.utc) - timedelta(hours=args.hours)
    seconds = args.hours * 3600

    with out_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["time", "path", "measurement", "value", "unit"])
        generate(writer, paths, measurements, start, seconds, args.interval, args.seed, args.drop_rate,
                 scenario["profiles"] if scenario else None)

    print(f"[OK] 已生成模拟数据：{out_path.resolve()}")
    print(f"     设备 {len(paths)} 个 × 测点 {len(measurements)} 个 × 约 {int(seconds // args.interval) + 1} 点")
    print("     注意：全部为合成数据，不含任何真实生产采样。")


if __name__ == "__main__":
    main()
