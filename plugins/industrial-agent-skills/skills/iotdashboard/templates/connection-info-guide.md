# 连接信息怎么填（给零基础用户）

这份文档回答一个问题：**"要接真数据，我到底要提供什么？"** 照着填即可，不用懂开发。
核心原则：**你只提供"非敏感信息"；账号密码 / token / 私钥永远不要发到聊天里，也不要发给我。**

---

## 一、先分清两类信息

| 类别 | 举例 | 能不能发给我 / 写进对话 | 放在哪 |
| --- | --- | --- | --- |
| **非敏感**：位置与结构 | 主机地址、端口、库名、表名、设备路径、字段名、单位、版本 | ✅ 可以 | 直接告诉我，或写进配置模板 |
| **敏感**：身份凭证 | 账号、密码、token、私钥、AK/SK、连接串里的口令、真实数据样本 | ❌ **绝不可以** | 只放在**你自己的本机**：`.env`、本机秘密存储、管理员配好的服务端环境变量 |

记一句口诀：**"地址和表名可以说，密码和 token 打死不说。"**

如果你不小心把密码或 token 贴进了对话：**不要紧张，但也不要继续用它**——先去数据源侧把它**轮换/作废**，再重新生成。我不会复述它，也不会把它写进任何文件或代码。

---

## 二、各库要提供什么（照格式填）

### 1. Apache IoTDB 1.3.x

```
数据源类型：IoTDB
版本：1.3.x（不确定就写"不确定"，我去查 SHOW VERSION 的办法）
模型：tree（树模型，路径像 root.xxx）或 table（表模型）
主机地址：如 10.173.3.27（只写地址，不写密码）
服务端口：如 6667（原生）／ REST 端口 18080
设备路径：如 root.factory.line1.pump01
要读的测点：如 temperature、pressure
单位：温度 °C、压力 kPa
时间列含义：时间戳是毫秒还是秒？时区？
```

判断你用的是不是 tree 模型：路径以 `root.` 开头、一层一层用点分隔 → tree。

### 2. InfluxDB 2.x

```
数据源类型：InfluxDB
版本：2.x（1.x 用另一种语言 InfluxQL，要区分）
URL：如 http://10.0.0.5:8086
org（组织名）：如 factory_a
bucket（桶名）：如 plant_telemetry
measurement（测量名）：如 pump
field（字段）：如 temperature、pressure
tag（标签，用于按设备筛选）：如 device=pump01
时间精度 / 时区：如纳秒、UTC
```

> token 是敏感信息：**不要发给我**。让管理员签发一个**只读 token**并配置到服务端环境变量，我只会引用变量名。

### 3. TDengine 3.x

```
数据源类型：TDengine
版本：3.x
主机地址：如 10.0.0.6
REST 端口：6041（taosAdapter 默认；实际以管理员确认为准）
数据库名 db：如 iot_db
超级表名 stable：如 meters
普通子表 / tag：如 d1001，tag 为 device
时间列名：通常是 ts
要读的列：如 current、voltage
```

> TDengine 默认账号 root/taosdata 只是初始值，生产必须改；凭据不要发给我。

### 4. TimescaleDB

```
数据源类型：TimescaleDB（本质是 PostgreSQL）
主机地址：如 10.0.0.7
端口：5432（PostgreSQL 默认）
数据库名：如 metrics_db
超表名 hypertable：如 conditions
时间列名：如 time 或 ts
要读的列：如 temperature、humidity
是否需要特定 schema / 时区
```

> 用只读数据库角色（GRANT SELECT）；连接串不要发给我。

### 5. QuestDB

```
数据源类型：QuestDB
主机地址：如 10.0.0.8
端口：8812（PG 协议）或 9000（REST）
表名：如 pump_metrics
designated timestamp 列名：如 timestamp
要读的列：如 temperature、pressure
```

### 6. ClickHouse

```
数据源类型：ClickHouse
主机地址：如 10.0.0.9
端口：8123（HTTP）或 9000（原生）
数据库名 / 表名：如 iot_db.pump_metrics
时间列名：如 ts
要读的列：如 temperature、pressure
```

### 7. VictoriaMetrics / Prometheus

```
数据源类型：VictoriaMetrics（或 Prometheus）
HTTP 地址：如 http://10.0.0.10:8428（Prometheus 为 9090）
指标名：如 pump_temperature_celsius
label：如 device="pump01"
```

> 这类库通常没有库内账号，靠网关鉴权；不要把地址裸奔公网。

### 8. GreptimeDB

```
数据源类型：GreptimeDB
主机地址：如 10.0.0.11
端口：4000（HTTP SQL）或 4002（MySQL 协议）或 4003（PG 协议）；默认只绑 127.0.0.1 且无鉴权，远程接入需管理员改监听并配账号
数据库名 / 表名：如 public.pump_metrics
时间列名：如 ts
要读的列：如 temperature、pressure
```

### 9. ThingsBoard

```
数据源类型：ThingsBoard
平台地址：如 http://10.0.0.12:8080
租户名：如 生产一部
设备名或设备 ID：如 pump01
遥测键名：如 temperature、pressure
```

> 设备 Access Token 是**写入凭据**，绝不提供；看板取数用只读角色账号，由管理员配到服务端。

---

## 三、连接信息"长什么样"——真实接口格式参考

下面只是**让我知道怎么取数**的格式说明，不是让你去执行。我会按这些格式生成查询和解析返回。

| 库 | 取数接口 | 请求里带什么 | 返回数据长什么样（关键字段） |
| --- | --- | --- | --- |
| IoTDB | `POST {host}:18080/rest/v2/query` | JSON：`{"sql":"..."}` + HTTP Basic 认证头 | `expressions`(列名)、`timestamps`(毫秒时间数组)、`values`(二维数组，每列一组值)；元数据查询列名在 `column_names`；body 加 `"row_limit":N` 限行，超限返回 HTTP 200 + `code=708`（字段名写错会被静默忽略）；`row_limit` 须大于预期返回行数，恰好相等也会触发 708（如预期 288 行设 300） |
| InfluxDB 2.x | `POST {url}/api/v2/query` | header `Authorization: Token <只读token>`、`Accept: application/csv`、body 是 Flux 脚本，带 `org` 参数 | 普通 CSV（无注释行），表头 `,result,table,_start,_stop,_time,_value,_field,_measurement,...` 首列为空；`#group/#datatype/#default` 注释行只在 JSON body 显式声明 dialect.annotations 时才有 |
| TDengine 3.x | `POST {host}:6041/rest/sql/{db}` | body 是 SQL 字符串 + Basic 认证头 | 成功：`code=0`、`column_meta`([[列名,类型,长度]])、`data`([[行值]])、`rows`（无 desc 字段）；失败也 HTTP 200，`code≠0` + `desc` 错误说明，须判 code；时间是 ISO8601 UTC 字符串 |
| TimescaleDB | PostgreSQL 驱动 / 网关 | 标准 SQL + 只读 role | 普通行集（列名 + 行），可用 `time_bucket()` 降采样 |
| QuestDB | PG 驱动（8812）/ `GET {host}:9000/exec?query=...` | SQL（`SAMPLE BY` 降采样） | JSON：`columns`、`dataset`、`count` |
| ClickHouse | `POST {host}:8123/` | SQL 文本 + 只读用户认证头 | 按 `FORMAT` 返回（常用 JSONEachRow） |
| VictoriaMetrics | `GET {host}:8428/api/v1/query_range` | PromQL + start/end/step 参数 | JSON：`data.result[].values`（[秒级时间戳, "值"字符串] 数组）；即时查询字段是单数 `value` |
| GreptimeDB | `POST {host}:4000/v1/sql?db=public` 或 MySQL/PG 驱动（4002/4003） | 表单 `sql=` 或驱动 SQL（`date_bin` 降采样） | JSON：`output[].records.rows`，时间戳为 epoch 数字 |
| ThingsBoard | `GET {host}/api/plugins/telemetry/DEVICE/{deviceId}/values/timeseries` | header `X-Authorization: Bearer <只读JWT>` + keys/startTs/endTs/interval/agg | JSON：`{键名: [{ts, value}]}`，时间戳为毫秒 |

**为什么给你看这个**：当你从管理员那里拿到"接口地址/端口/库名"时，就能对上号，知道缺哪项。你不用自己拼这些请求——告诉我上面第二节的信息即可。

---

## 四、我绝不会让你提供 / 我绝不会外发的东西

- 任何账号的**密码**、**token**、**私钥**、**AK/SK**；
- 含口令的完整连接串（如 `postgres://user:pass@host/db`）；
- **真实生产数据样本**和截图（要演示就用模拟数据）；
- 把这些内容上传到外部云、在线文档、粘贴板、外部大模型或发到群里。

这些都**只能留在你自己的本机**。确需保存，写入本机已被 `.gitignore` 排除的 `.env`，或由管理员配到服务端。详见 `@references/access-safety.md`。

---

## 五、你可以直接复制的提问模板

> 我想接真数据了。数据源是【IoTDB / InfluxDB / TDengine / TimescaleDB / QuestDB / ClickHouse / VictoriaMetrics / GreptimeDB / ThingsBoard】，版本【不确定/具体版本】，我想看【设备/指标】，路径或表名是【……】（不确定就说不确定），单位【……】，看最近【24 小时】。地址端口db这些我放在本机配置里了，账号密码我不发给你。请告诉我还缺什么、该怎么让管理员配合。

我会据此告诉你：还差哪些信息、每种接入方式需要什么、该向管理员要什么、以及我准备的只读查询长什么样——**在你明确批准前不会执行任何真实查询**。
