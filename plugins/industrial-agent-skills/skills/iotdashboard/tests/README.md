# 四库 Mock 自测环境

这个目录让技能在**不连任何真实数据库**的前提下，验证"生成的查询和连接格式到底能不能跑通"。

## 能验证什么

| 库 | 模拟的真实接口 | 返回格式（按官方文档核对） |
| --- | --- | --- |
| Apache IoTDB 1.3.x | `POST /iotdb/rest/v2/query` | `{expressions, timestamps, values}` |
| InfluxDB 2.x | `POST /influxdb/api/v2/query` | annotated CSV（`#group/#datatype/#default` + 表头） |
| TDengine 3.x | `POST /tdengine/rest/sql/<db>` | `{code, desc, column_meta, data, rows}` |
| TimescaleDB | `POST /timescale/query` | `{columns, rows, rowcount}`（模拟 PG 行集） |

数据：3 台泵 × 温度/压力 × 最近 24h / 5 分钟，固定随机种子，全部为**合成值**。

## 怎么跑

```bash
cd tests
python run_mock_tests.py
```

期望输出：`结果：PASS=24  FAIL=0`，退出码 0。

测试覆盖：鉴权拒绝（401）、元数据查询、降采样（IoTDB `GROUP BY` / Flux `aggregateWindow` / TDengine `INTERVAL` / `time_bucket`）、最新值、只读校验器放行合法查询（含 QuestDB `SAMPLE BY`、含 SET 列名、ClickHouse `SETTINGS` 子句）并拦截 `DROP`/全库无界/`SET` 管理语句。

## 想单独起服务手动调

```bash
python mock_tsdb_server.py        # 监听 127.0.0.1:18080
```

然后在别的终端用 curl 调（凭据是 mock 里的假值，仅为演示 Basic/Token 头位置）：

```bash
# IoTDB
curl -H 'Content-Type:application/json' -H 'Authorization: Basic ZGFzaGJvYXJkX3JvOnJlYWRvbmx5' \
  -X POST --data '{"sql":"show devices"}' http://127.0.0.1:18080/iotdb/rest/v2/query

# InfluxDB（body 为 Flux）
curl -H 'Authorization: Token read-only-token' -H 'Accept: application/csv' \
  -H 'Content-type:application/vnd.flux' -X POST --data-binary @q.flux \
  http://127.0.0.1:18080/influxdb/api/v2/query

# TDengine
curl -H 'Authorization: Basic ZGFzaGJvYXJkX3JvOnJlYWRvbmx5' \
  -X POST --data 'SELECT _WSTART, AVG(current) FROM meters INTERVAL(5m)' \
  http://127.0.0.1:18080/tdengine/rest/sql/iot_db

# TimescaleDB
curl -H 'Content-Type:application/json' \
  -X POST --data '{"sql":"SELECT time_bucket('"'"'5 min'"'"',time) AS b, avg(t) FROM m GROUP BY b LIMIT 10"}' \
  http://127.0.0.1:18080/timescale/query
```

## 边界与诚实说明

- 这是**格式与连通性**的自测，不是数据库引擎的完整实现：mock 只识别查询意图（元数据/降采样/最新值/空值）并按真实响应格式返回合成数据，**不做完整 SQL/Flux 解析**。
- 通过 mock ≠ 真实库一定能跑通。真实环境仍受版本、方言细节、权限、网络、数据量影响；接真库前按 `@references/connection-methods.md` 和 `@templates/acceptance-checklist.md` 验收。
- mock 里的账号/token 都是**假值**（`dashboard_ro/readonly`、`read-only-token`），仅演示凭据在 HTTP 头里的位置，**不含任何真实敏感信息**。
