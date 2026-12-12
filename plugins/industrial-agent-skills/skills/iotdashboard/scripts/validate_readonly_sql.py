#!/usr/bin/env python3
"""静态检查时序库查询是否"只读且有界"，作为生成查询后的自查辅助。

支持方言：
  - sql   : SQL 类方言（IoTDB 树模型 / TDengine / TimescaleDB / 标准 SQL）
  - flux  : InfluxDB 2.x Flux 脚本
  - auto  : 自动判断（默认）—— 含 "|>" 或 "from(bucket" 视为 flux，否则 sql

这不是数据库权限的替代品——真正的只读边界由数据库账号/token 与网络策略强制。
本脚本只做文本层面的启发式检查，帮助发现明显的高风险查询。

用法：
    python validate_readonly_sql.py "SELECT AVG(t) FROM root.a.b GROUP BY ([1,2), 5m) LIMIT 10"
    python validate_readonly_sql.py --dialect flux 'from(bucket:"b") |> range(start:-24h) |> filter(fn:(r)=>r._field=="t")'
    python validate_readonly_sql.py --file queries.sql
    echo "DROP TABLE x" | python validate_readonly_sql.py -

退出码：0 = 全部通过；1 = 发现需要关注的问题。
"""

import argparse
import re
import sys

WRITE_KEYWORDS = [
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE",
    "GRANT", "REVOKE", "KILL", "LOAD", "UNLOAD", "FLUSH", "MERGE",
    "REPAIR", "START", "STOP",
]
# 注：SET 不放进上表——列名恰为 set 的只读查询（如 SELECT ts, SET FROM ...）
# 会被误伤。SET 管理语句以 SET 开头，已被下方 READ_PREFIXES 语句头检查拦截；
# UPDATE ... SET ... 则由 UPDATE 关键字拦截。ClickHouse 的 SETTINGS 子句是
# 只读查询参数，同样不应拦截。
# 只允许这些"读"语句开头（SHOW/COUNT 为元数据读，SELECT 为数据读）
READ_PREFIXES = ("SELECT", "SHOW", "COUNT", "DESCRIBE", "DESC", "EXPLAIN", "WITH")
# Flux 里的写/管理函数（不允许出现在只读看板查询里）
FLUX_WRITE_FUNCS = [
    "to(", "write(", "delete(", "createBucket(", "deleteBucket(",
    "updateBucket(", "createLabel(", "deleteLabel(", "createTask(",
]
# Flux 里允许出现的只读函数（用于正向提示，不作为硬性白名单）
FLUX_READ_FUNCS = ["from(", "range(", "filter(", "aggregateWindow(", "mean(",
                   "last(", "first(", "sum(", "max(", "min(", "fill(", "yield(",
                   "group(", "pivot(", "keep(", "map("]


def strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.DOTALL)
    text = re.sub(r"(?m)//[^\n]*", " ", text)
    text = re.sub(r"--[^\n]*", " ", text)
    return text


def strip_string_literals(text: str) -> str:
    """把引号字符串替换为空，避免把字符串里的词误判为关键字/函数。"""
    text = re.sub(r"'(?:[^'\\]|\\.)*'", " ", text)
    text = re.sub(r'"(?:[^"\\]|\\.)*"', " ", text)
    return text


def split_sql(sql: str):
    return [s.strip() for s in sql.split(";") if s.strip()]


def check_sql_statement(stmt: str):
    """返回 (问题列表, 提示列表)。"""
    issues, notes = [], []
    code = strip_string_literals(strip_comments(stmt))
    first = re.match(r"([A-Za-z]+)", code)
    head = first.group(1).upper() if first else ""

    if head and head not in READ_PREFIXES:
        issues.append(f"语句以 '{head}' 开头，不属于只读查询（允许：{', '.join(READ_PREFIXES)}）")

    for kw in WRITE_KEYWORDS:
        if re.search(r"\b" + kw + r"\b", code):
            issues.append(f"包含写/管理关键字 '{kw}'")

    if head in ("SELECT", "COUNT"):
        has_interval = bool(re.search(r"\bINTERVAL\s*\(", code, flags=re.IGNORECASE))
        has_time_col = bool(re.search(r"\bTIME\b", code, flags=re.IGNORECASE) or re.search(r"\bTS\b", code, flags=re.IGNORECASE))
        if not has_time_col and not has_interval:
            # 不强判：TimescaleDB/TDengine 时间列名可能是 time/ts/其他；INTERVAL 窗口本身隐含时间维度
            notes.append("未显式出现时间列（time/ts），请确认时间范围是否有界")
        if (not re.search(r"\bLIMIT\b", code, flags=re.IGNORECASE)
                and not re.search(r"\bGROUP BY\b", code, flags=re.IGNORECASE)
                and not has_interval):
            # INTERVAL(...) 是 TDengine 的降采样手段，等价于 GROUP BY，不应判为无界
            issues.append("SELECT 查询缺少 LIMIT（或降采样 GROUP BY / TDengine INTERVAL），可能无界")

    if re.search(r"SELECT\s+INTO\b", code, flags=re.IGNORECASE):
        issues.append("SELECT INTO 会写回数据，不允许")
    if re.search(r"root\.\*\*", code) and not re.search(r"\bLIMIT\b", code, flags=re.IGNORECASE):
        issues.append("root.** 全库通配且无 LIMIT，禁止用于图表查询")
    # TDengine 窗口子句不能与 GROUP BY 同用
    if re.search(r"\bINTERVAL\s*\(", code, flags=re.IGNORECASE) and re.search(r"\bGROUP\s+BY\b", code, flags=re.IGNORECASE):
        issues.append("TDengine: INTERVAL 窗口子句不能与 GROUP BY 同用")
    return issues, notes


def check_flux(script: str):
    """返回 (问题列表, 提示列表)，针对单个 Flux 脚本。"""
    issues, notes = [], []
    code = strip_string_literals(strip_comments(script))

    if not re.search(r"from\s*\(\s*bucket\s*:", code, flags=re.IGNORECASE):
        issues.append("Flux 缺少 from(bucket:...) 数据源")
    if not re.search(r"range\s*\(", code, flags=re.IGNORECASE):
        issues.append("Flux 缺少 range()：InfluxDB 会拒绝无时间范围的查询，且可能造成全表扫描")

    for fn in FLUX_WRITE_FUNCS:
        if re.search(re.escape(fn), code, flags=re.IGNORECASE):
            issues.append(f"Flux 含写/管理函数 '{fn[:-1]}'，只读看板不允许")

    if "|>" not in code:
        notes.append("未看到管道符 '|>'，请确认这是完整 Flux 脚本")
    if not re.search(r"filter\s*\(", code, flags=re.IGNORECASE):
        notes.append("未看到 filter()，请确认是否需要按 measurement/field/设备过滤")
    if not re.search(r"aggregateWindow\s*\(|limit\s*\(|last\s*\(", code, flags=re.IGNORECASE):
        notes.append("未看到降采样/限量/最新值函数，请确认返回数据量有界")
    return issues, notes


def detect_dialect(text: str, given: str) -> str:
    if given != "auto":
        return given
    return "flux" if ("|>" in text or re.search(r"from\s*\(\s*bucket", text, flags=re.IGNORECASE)) else "sql"


def main():
    ap = argparse.ArgumentParser(description="检查时序库查询是否只读且有界（SQL/Flux）")
    ap.add_argument("sql", nargs="?", help="查询文本；传 '-' 表示从标准输入读取")
    ap.add_argument("--file", help="从文件读取（SQL 可多条以 ; 分隔；Flux 整个文件当一个脚本）")
    ap.add_argument("--dialect", choices=["auto", "sql", "flux"], default="auto",
                    help="方言，默认 auto（含 |> 或 from(bucket: 判为 flux）")
    args = ap.parse_args()

    if args.file:
        text = open(args.file, encoding="utf-8").read()
    elif args.sql == "-":
        text = sys.stdin.read()
    elif args.sql:
        text = args.sql
    else:
        ap.error("请提供查询文本、--file 或 -")

    dialect = detect_dialect(text, args.dialect)
    print(f"[方言] {dialect}")

    items = [text] if dialect == "flux" else split_sql(text)
    if not items or not any(i.strip() for i in items):
        print("[!] 未解析到任何查询")
        return 1

    total_issues = 0
    for idx, stmt in enumerate(items, 1):
        issues, notes = check_flux(stmt) if dialect == "flux" else check_sql_statement(stmt)
        preview = re.sub(r"\s+", " ", stmt)[:90]
        if issues:
            total_issues += len(issues)
            print(f"[{idx}] ⚠ {preview}")
            for issue in issues:
                print(f"      - {issue}")
        else:
            print(f"[{idx}] ✓ {preview}")
        for note in notes:
            print(f"      · 提示：{note}")

    print()
    if total_issues:
        print(f"[结果] 发现 {total_issues} 处需要关注。请人工确认后，再交由数据负责人批准执行。")
        print("       提示：本检查不替代数据库账号/token 的只读授权。")
        return 1
    print("[结果] 全部通过（仅文本层启发式检查，不替代数据库权限）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
