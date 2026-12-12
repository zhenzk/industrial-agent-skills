# 主流时序库只读查询速查（八库并列）

面向"生成看板/报表查询"的只读场景。**方言不混用**：先确认用户实际用的库与版本，再套对应语法。
所有示例路径 / 表名 / bucket 均为**虚构占位**（`<...>`），仅说明格式，未对任何真实库执行。
空值与最新值的处理口径须由数据负责人确认。

---

## 0. 先定位方言（必做）

| 用户说的 | 实际要确认 | 用哪套语法 |
| --- | --- | --- |
| IoTDB | 版本（1.3.x？）、tree 还是 table 模型 | 树模型 SQL（本页 §1 / `iotdb-tree-sql.md`）；table 模型另议 |
| InfluxDB | 2.x 还是 1.x | 2.x 用 Flux（本页 §2）；1.x 用 InfluxQL |
| TDengine | 3.x？超级表/普通表 | TDengine SQL（本页 §3） |
| TimescaleDB | PostgreSQL + Timescale 扩展？超表名 | 标准 SQL + `time_bucket()`（本页 §4） |
| QuestDB | designated timestamp 列名 | SQL + `SAMPLE BY`（本页 §5） |
| ClickHouse | 表引擎/分区键、时间列名 | SQL + `toStartOfInterval`（本页 §6） |
| VictoriaMetrics | 指标名与 label | PromQL / MetricsQL（本页 §7） |
| GreptimeDB | MySQL 还是 PG 协议接入 | SQL + `date_bin`（本页 §8） |

---

## 1. Apache IoTDB（树模型 SQL，V1.3.x）

路径以 `root.` 开头；时间窗 `GROUP BY ([start,end), interval)`；空值 `FILL`。

```sql
-- 元数据（先探明路径）
SHOW DEVICES;
SHOW TIMESERIES root.factory.**;

-- 降采样：某泵温度每 5 分钟均值（最近 24 小时，有界）
SELECT AVG(temperature) AS avg_temp
FROM root.demo.plantA.line1.pump01
WHERE time >= <startTime> AND time < <endTime>
GROUP BY ([<startTime>, <endTime>), 5m)
LIMIT 288;

-- 最新值（有界 + 限量）
SELECT LAST temperature
FROM root.demo.plantA.line1.pump01
WHERE time >= <startTime>
LIMIT 1;

-- 空值填充
SELECT temperature
FROM root.demo.plantA.line1.pump01
WHERE time >= <startTime> AND time < <endTime>
FILL(PREVIOUS)
LIMIT 288;
```

要点：树模型**不用** `date_bin`；`root.**` 无限制不用于图表查询。注意原始查询的 `FILL(PREVIOUS)` 只填已有时间戳上的空值、**不造缺失时间戳**；要补齐等间隔点必须用 `GROUP BY ([start,end),5m) FILL(PREVIOUS)`。经 REST V2 查询时 body 的 `row_limit` 须**大于**预期返回行数：返回恰好等于 `row_limit` 也会触发 `code=708`（如上例预期 288 行，`row_limit` 应设 300）。更多函数与坑见 `@references/iotdb-tree-sql.md`。

## 2. InfluxDB 2.x（Flux）

Flux 查询三要素：`from(bucket)` 数据源 + `range(start, stop)` 时间范围 + `filter()` 过滤。
**没有 `range()` 会被拒**（天然防止无界查询）；管道符 `|>` 串联；结果用 `yield()` 输出。

```flux
// 原始数据：某 measurement 的某 field，最近 24 小时
from(bucket: "<bucket>")
  |> range(start: -24h)
  |> filter(fn: (r) =>
      r._measurement == "<measurement>" and
      r._field == "temperature" and
      r.device == "<device>")

// 降采样：每 5 分钟温度均值（最近 24 小时）
from(bucket: "<bucket>")
  |> range(start: -24h)
  |> filter(fn: (r) =>
      r._measurement == "<measurement>" and r._field == "temperature")
  |> aggregateWindow(every: 5m, fn: mean, createEmpty: false)
  |> yield(name: "mean")

// 最新值：按设备过滤后取最后一个
from(bucket: "<bucket>")
  |> range(start: -24h)
  |> filter(fn: (r) => r._field == "temperature" and r.device == "<device>")
  |> last()
```

要点：
- 相对范围 `-24h`、`-1h` 相对 now；绝对范围 `range(start: 2026-01-01T00:00:00Z, stop: 2026-01-02T00:00:00Z)`。
- `createEmpty: false` 跳过空窗（等价于不补点）；要补点用 `createEmpty: true` 再配合 `fill()`。`aggregateWindow` 返回的 `_time` 是**窗口结束时刻**（最后一窗等于 range stop），画图对齐时留意。最新值查询建议带 `_measurement` 过滤，避免同名 field 多表返回。
- 1.x 的 InfluxQL 是类 SQL（`SELECT MEAN("temperature") FROM ... WHERE time > now() - 24h GROUP BY time(5m) fill(previous)`），**与 Flux 不混用**；先问版本。

## 3. TDengine 3.x（类标准 SQL）

时间列常名 `ts`；超级表按 tag 用 `PARTITION BY TBNAME`；降采样用 `INTERVAL()` + 伪列 `_wstart/_wend`；空值 `FILL()`。
**窗口子句不能与 `GROUP BY` 同用**。

```sql
-- 降采样：最近 24 小时每 10 分钟电流均值/最大值，缺窗用前一个非 NULL 值填充
SELECT _WSTART, _WEND, AVG(current), MAX(current)
FROM meters
WHERE ts >= NOW - 1d AND ts <= NOW
INTERVAL(10m)
FILL(PREV);

-- 按设备（子表）分别降采样：每 10 分钟电压均值
SELECT _wstart, tbname, avg(voltage)
FROM meters
PARTITION BY tbname
INTERVAL(10m);

-- 时间范围过滤 + 限量
SELECT ts, current, voltage
FROM d1001
WHERE ts >= '2026-01-01 00:00:00' AND ts < '2026-01-02 00:00:00'
LIMIT 100;
```

要点：
- 时间单位字符：`a` 毫秒、`b` 纳秒、`u` 微秒、`s` 秒、`m` 分、`h` 时、`d` 天、`w` 周、`n` 月、`y` 年。
- `FILL` 模式：`NONE`（默认）/ `VALUE, x` / `PREV` / `NULL` / `LINEAR` / `NEXT`；窗口投影模式仅支持 NONE/NULL/NULL_F/VALUE/VALUE_F。
- 聚合函数限于单输出：`count/avg/sum/stddev/percentile/min/max/first/last` 等；`top/bottom/diff` 不能进降采样 SELECT。
- 最新值可用 `LAST_ROW` 或按时间倒序 `ORDER BY ts DESC LIMIT 1`（以目标版本支持为准，先小样本验证）。

## 4. TimescaleDB（标准 PostgreSQL SQL + time_bucket）

本质 PostgreSQL，`time_bucket(bucket_width, ts [, offset|origin|timezone])` 做降采样，配 `GROUP BY`、`AVG` 等标准聚合、`ORDER BY ... DESC LIMIT n`。

```sql
-- 降采样：每 5 分钟 CPU 均值，取最近 10 个桶
SELECT time_bucket('5 minutes', time) AS five_min, avg(cpu)
FROM metrics
GROUP BY five_min
ORDER BY five_min DESC
LIMIT 10;

-- 带时间范围过滤
SELECT time_bucket('1 hour', ts) AS hour_bucket, avg(temperature) AS avg_temp
FROM weather
WHERE ts >= TIMESTAMPTZ '2026-01-01' AND ts < TIMESTAMPTZ '2026-01-02'
GROUP BY hour_bucket
ORDER BY hour_bucket DESC
LIMIT 24;

-- 最新值：标准 SQL
SELECT ts, temperature, pressure
FROM weather
ORDER BY ts DESC
LIMIT 1;
```

要点：
- `time_bucket` 类似 PG 的 `date_bin`，但支持月及更长间隔，且可用 `timezone` 参数按时区对齐。
- 标准 SQL 语法，无特殊方言限制；`LIMIT` 有界即可。
- 空值用 PG 常规手段（`COALESCE`、`FILTER (WHERE ...)`），按数据口径确认。注意 `time_bucket`+`GROUP BY` **不产生空桶**（缺口桶直接缺席，COALESCE 补不出不存在的行）；要补齐等间隔桶用 `time_bucket_gapfill('5 minutes', ts)` 或 generate_series 左连接。

## 5. QuestDB（SQL + SAMPLE BY）

类标准 SQL；降采样用 `SAMPLE BY` 分桶 + `FILL` 填充，依赖表的 **designated timestamp** 列。
查询通道：PG 线协议（8812）或 REST（9000）；写入走 ILP 行协议（9009，本技能默认不用）。

```sql
-- 降采样：最近 24 小时每 5 分钟温度均值/最小/最大/计数
SELECT timestamp AS bucket, avg(temperature), min(temperature), max(temperature), count(temperature)
FROM pump_metrics
WHERE timestamp >= '2026-01-01T00:00:00Z' AND timestamp < '2026-01-02T00:00:00Z'
SAMPLE BY 5m FILL(PREV)
LIMIT 288;

-- 最新值：LATEST ON 按设备取最后一行
SELECT * FROM pump_metrics LATEST ON timestamp PARTITION BY device;
```

要点：
- `SAMPLE BY` 桶宽单位：`s/m/h/d/w/y` 等；`FILL` 模式：`NULL` / `PREV` / `LINEAR` / `NONE`（默认不补）。
- 时间戳默认微秒精度；时间过滤写全范围再 `SAMPLE BY`，不要无界扫表。
- `LATEST ON ... PARTITION BY` 是取最新值的惯用法，先小样本验证版本支持。

## 6. ClickHouse（SQL + toStartOfInterval）

偏 OLAP 历史报表与大宽表分析。降采样用 `toStartOfInterval` / `toStartOfMinute` 分桶，
补空桶用 `WITH FILL STEP`；固定报表优先查物化视图预聚合的分钟/小时表。
查询通道：HTTP（8123）或原生 TCP（9000）。

```sql
-- 降采样：每 5 分钟温度均值/最小/最大/计数，补空桶
SELECT toStartOfInterval(ts, INTERVAL 5 MINUTE) AS bucket,
       avg(temperature), min(temperature), max(temperature), count()
FROM pump_metrics
WHERE ts >= '2026-01-01 00:00:00' AND ts < '2026-01-02 00:00:00'
GROUP BY bucket ORDER BY bucket
WITH FILL STEP INTERVAL 5 MINUTE
LIMIT 288;

-- 最新值
SELECT ts, temperature FROM pump_metrics ORDER BY ts DESC LIMIT 1;
```

要点：
- 查询必须带时间过滤吃分区裁剪；大表再加 `SETTINGS max_execution_time=10` 限时（只读参数，不是 SET 语句）。
- `FINAL` 修饰符会强制合并去重、代价大，非必要不用；口径先与数据负责人确认。
- 写入侧忌单行高频 insert（攒批再写）——本技能只读，但给管理员提建议时可提。

## 7. VictoriaMetrics（PromQL / MetricsQL）

指标型时序库（设备状态、KPI），**不是宽表测点明细库**，没有 SQL。
查询走 HTTP API（8428）：`query_range` 的 `step` 即降采样粒度；写入靠 remote_write / import（本技能默认不用）。

```promql
# 最近 24 小时温度 5 分钟均值（query_range: start/end/step=5m）
avg_over_time(pump_temperature_celsius{device="pump01"}[5m])

# 最新值（query 即时查询）
pump_temperature_celsius{device="pump01"}
```

要点：
- 窗口 `[5m]` 与 step 的关系：窗口 ≥ step 才不丢点；min/max/count 换 `min_over_time` / `max_over_time` / `count_over_time`。
- label 过滤写全（`{device="pump01"}`），不要无选择器扫全部序列；返回序列数设上限。
- Prometheus 部署同理（HTTP 9090，PromQL 语法基本一致）；长保留通常配 VictoriaMetrics。

## 8. GreptimeDB（SQL + date_bin）

国产云原生时序库；HTTP SQL（4000，`POST /v1/sql?db=public`）、MySQL 线协议（4002）/ PostgreSQL 线协议（4003）查 SQL，也兼容 PromQL。默认只绑 127.0.0.1 且无鉴权，远程/只读账号需管理员配置。
降采样用 `date_bin` 分桶（与 TimescaleDB 的 `time_bucket` 形态相近，**函数名不同，别混用**）。

```sql
-- 降采样：每 5 分钟温度均值/最小/最大/计数
SELECT date_bin(INTERVAL '5 minutes', ts) AS bucket,
       avg(temperature), min(temperature), max(temperature), count(temperature)
FROM pump_metrics
WHERE ts >= '2026-01-01 00:00:00' AND ts < '2026-01-02 00:00:00'
GROUP BY bucket ORDER BY bucket
LIMIT 288;
```

要点：
- 生态尚浅：先确认版本与接入协议（MySQL/PG 驱动差异），语法以目标版本官方文档为准。
- 官方 ingester 客户端以 Go/Java 为主；TS ingester 许可未明，不要推荐用户使用。
- 空值填充无统一 FILL 语法（缺口桶直接缺席），按口径用 `COALESCE` 或前端断线显示，先与数据负责人确认。`date_bin` 用 `INTERVAL '5 minutes'` 写法桶精度与 ts 列一致（字符串写法桶为纳秒精度）；HTTP JSON 时间戳为 epoch 数字、无时区时间按 UTC 解释。

---

## 跨库对照：同一需求怎么写

| 需求 | IoTDB | InfluxDB 2.x (Flux) | TDengine | TimescaleDB |
| --- | --- | --- | --- | --- |
| 最近 24h 温度每 5 分钟均值 | `GROUP BY ([s,e),5m)` + `AVG(temperature)` | `range(-24h)` + `aggregateWindow(every:5m,fn:mean)` | `INTERVAL(5m)` + `avg(current)` | `time_bucket('5 min',ts)` + `avg()` + `GROUP BY` |
| 最新值 | `LAST temperature ... LIMIT 1` | `last()` | `LAST_ROW` / `ORDER BY ts DESC LIMIT 1` | `ORDER BY ts DESC LIMIT 1` |
| 缺测填充 | `FILL(PREVIOUS)` | `fill()` / `createEmpty:true` | `FILL(PREV)` | `COALESCE` / 口径确认 |
| 有界手段 | `WHERE time` + `LIMIT` | `range()` 必填 | `WHERE ts` + `LIMIT` | `WHERE ts` + `LIMIT` |

新增四库同一需求（最近 24h 温度每 5 分钟均值）：

| 需求 | QuestDB | ClickHouse | VictoriaMetrics | GreptimeDB |
| --- | --- | --- | --- | --- |
| 降采样 | `SAMPLE BY 5m FILL(PREV)` | `toStartOfInterval(ts, INTERVAL 5 MINUTE)` + `WITH FILL STEP` | `avg_over_time(metric[5m])` + step=5m | `date_bin(INTERVAL '5 minutes', ts)` + `GROUP BY` |
| 最新值 | `LATEST ON timestamp PARTITION BY device` | `ORDER BY ts DESC LIMIT 1` | 即时 query | `ORDER BY ts DESC LIMIT 1` |
| 缺测填充 | `FILL(PREV/NULL/LINEAR)` | `WITH FILL` | 窗口函数自然断点 | `COALESCE` / 口径确认 |
| 有界手段 | `WHERE timestamp` + `LIMIT` | `WHERE ts` + `LIMIT` + `SETTINGS max_execution_time` | start/end/step + label 过滤 | `WHERE ts` + `LIMIT` |

## 生成查询前的统一自查

1. 库与版本、方言确认了吗？没确认标"待确认"，不猜。
2. 时间范围有界吗？行数/超时上限设了吗？
3. 路径 / 表名 / bucket / tag 是否来自用户提供或元数据查询，而非编造？
4. 聚合口径、单位、时区、缺测规则是否与数据负责人核对？
5. 只返回页面需要的字段，敏感字段脱敏了吗？

## 官方手册（核对语法时优先查）

- IoTDB V1.3.x：`https://iotdb.apache.org/zh/UserGuide/V1.3.x/SQL-Manual/SQL-Manual.html`
- InfluxDB 2.x Flux：`https://docs.influxdata.com/influxdb/v2/query-data/get-started/query-influxdb/`
- TDengine 3.x：`https://docs.tdengine.com/3.2/taos-sql/distinguished`（时序扩展：窗口/FILL/PARTITION）
- TimescaleDB `time_bucket`：`https://docs.timescale.com/api/latest/hyperfunctions/time_bucket/`
- QuestDB `SAMPLE BY`：`https://questdb.com/docs/query/sample-by/`
- ClickHouse 日期时间函数：`https://clickhouse.com/docs/sql-reference/functions/date-time-functions`
- VictoriaMetrics MetricsQL：`https://docs.victoriametrics.com/metricsql/`
- GreptimeDB 文档：`https://docs.greptime.com/`
