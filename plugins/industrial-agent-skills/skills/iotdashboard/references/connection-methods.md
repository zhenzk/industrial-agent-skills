# 数据接入方式对比：工具、网络与权限（多时序库）

本页帮用户判断"用哪种方式把时序库数据读到看板/Agent"。**核心原则：选能满足目标的最窄能力**——能用已管理的 Grafana 或只读查询 API，就不要交 SSH；能让 Agent 只用受限 MCP 查询，就不要给任意 SQL/shell。

适用库：Apache IoTDB、InfluxDB、TDengine、TimescaleDB、QuestDB、ClickHouse、VictoriaMetrics、GreptimeDB（及 ThingsBoard 平台、WebSocket 实时推送、OPC UA / Kafka / 业务 API 等接入；ThingsBoard 见 `@references/thingsboard.md`，WebSocket 见 `@references/websocket-realtime.md`）。
任何方式都要先确认：**谁授权、读哪些库/表/路径、什么时间窗、多少行、多久超时、结果怎么脱敏、操作怎么留痕**。

## 一览

| 方式 | 需要的工具/组件 | 网络条件 | 所需权限 | 适合谁 | 主要风险 |
| --- | --- | --- | --- | --- | --- |
| HTTP REST API（推荐用于页面） | 库自带的 HTTP 查询接口；HTTP 客户端 | 能访问该库 HTTP 端口 | HTTP 鉴权 + 库内只读账号/只读 token | 服务端/后端取数 | 端口暴露、把凭据放前端、无 TLS |
| Grafana + 对应数据源插件 | Grafana；该库的 datasource 插件 | Grafana 能访问库 HTTP 端口 | Grafana 角色 + 库只读账号 | 标准监控看板（最省事） | 插件与库版本不匹配 |
| 数据库驱动（JDBC / Python 客户端） | 对应语言的官方驱动；一个后端服务 | 服务端能连库服务端口 | 服务端进程持有的只读账号 | 自建后端、数据分析 | 把连接串/密码写进代码 |
| MCP Server（Agent 开发辅助） | 兼容 Agent + 该库 MCP server | MCP 进程所在机器能连库 | 宿主审批 + 库只读账号 | 开发期让 Agent 看 schema/写查询 | 权限默认 advisory，不等于库授权 |
| SSH 隧道 | SSH 客户端；known_hosts；本地/跳板机 | 隧道两端网络可达 | SSH 账号（非管理员）+ 库只读账号 | 内网无直达、必须转发 | **能力最宽，误操作风险最高** |
| 现有业务 API | 已有的受控后端接口 | 调用方可达 | 接口自身鉴权 | 已有中台/网关的组织 | 接口文档与授权范围要另行确认 |
| WebSocket 实时推送 | 服务端 WS 网关/转发服务；浏览器原生 WebSocket 或 MQTT over WS 客户端 | 能访问 wss 端口（生产必须 TLS）；中间代理空闲超时 > 心跳间隔 | 短期只读令牌（首帧认证）或同站 Cookie 会话；服务端按权限过滤主题 | 秒级实时值/告警状态（历史仍查时序库） | Token 拼 URL 进日志、断线假装实时、越权订阅未在服务端拦截；详见 `@references/websocket-realtime.md` |

## 各库的 HTTP 查询接口（要点）

### Apache IoTDB（REST V2）

- **启用**：二进制包的 `conf/iotdb-system.properties` 是精简版、默认没有这一行（模板文件里默认 `false`）；在该文件**追加一行** `enable_rest_service=true` 后重启，REST 端口默认 `18080`（`rest_service_port` 可改）。
- **鉴权**：除 `/ping` 外均用 HTTP Basic `Authorization: Basic base64(user:password)`。
- **查询**：`POST /rest/v2/query`，body 形如 `{"sql":"select s3, s4 from root.sg27 limit 2"}`；`/rest/v2/nonQuery` 用于非查询（本技能默认不用）。body 可加 `"row_limit":N` 限行，超限返回 HTTP 200 + `code=708`；**实测边界：`row_limit` 须大于预期返回行数**——返回行数恰好等于 `row_limit` 时也会触发 708（如预期 288 行应设 300）。

### InfluxDB 2.x

- **鉴权**：HTTP Header `Authorization: Token <api-token>`（只读场景用只读 token）。
- **查询**：`POST /api/v2/query`，Header `Accept: application/csv`、`Content-Type: application/vnd.flux`，body 为 Flux 脚本；需指定 `org` 参数。
- **要点**：token 只在服务端持有；为看板单独签发只读 token，不要用全权限 token。

### TDengine 3.x

- **方式**：官方提供 REST 接口（`POST /rest/sql` 或 `/rest/sql/{db}`，body 为 SQL 纯文本，HTTP Basic 或 Token）与 jdbc/Python 连接器；TAOSKeeper/Grafana 插件也可用。Token 经 `GET /rest/login/{user}/{password}` 获取、请求头 `Authorization: Taosd <token>`，但凭据走 URL 易进日志，**优先 Basic**。
- **要点**：REST 默认端口 6041（taosadapter 配置），以实际部署为准，不猜；只读账号限定库/表。**错误也返回 HTTP 200**（成功 `code=0`，失败 `code≠0` 带 `desc`），解析必须判 `code`、不能只看 HTTP 状态；REST 时间返回 ISO8601 **UTC** 字符串，看板侧做时区转换。

### TimescaleDB

- **本质**：就是 PostgreSQL，直接用 PG 的驱动（psycopg2 / JDBC）或标准 `psql`/HTTP 网关连；查询为标准 SQL + `time_bucket()`。
- **要点**：用只读 role（GRANT SELECT），连接串/凭据在服务端；走企业已有的 PG 网关/代理更稳妥。

### QuestDB

- **查询通道**：PG 线协议（8812，任意 PG 驱动）或 REST（9000，`GET /exec?query=...`）；写入走 ILP 行协议（9009），本技能默认不用。
- **要点**：REST 默认无鉴权时更要靠网络隔离 + 只读账号；`SAMPLE BY` 依赖 designated timestamp 列，先确认表结构。

### ClickHouse

- **查询通道**：HTTP（8123，`POST /` 带 SQL）或原生 TCP（9000，官方驱动）。
- **要点**：建只读用户并限 `readonly` profile 与最大执行时间；查询带时间过滤吃分区裁剪；凭据只在服务端。

### VictoriaMetrics（及 Prometheus）

- **查询通道**：HTTP Query API（VictoriaMetrics 8428 / Prometheus 9090），`query` 即时查、`query_range` 带 step 降采样。
- **要点**：指标型数据，label 过滤写全、序列数设上限；通常无库内账号体系，靠网关/反向代理做鉴权与网络隔离，不要裸奔公网。

### GreptimeDB

- **查询通道**：HTTP SQL（4000，`POST /v1/sql?db=public` 表单字段 `sql=`，看板后端取数最省事）；MySQL 线协议（4002）/ PostgreSQL 线协议（4003）用对应驱动查 SQL；gRPC 4001；也兼容 PromQL（`/v1/prometheus/api/v1/query`）。
- **要点**：生态尚浅，先确认版本与协议细节；官方 ingester 以 Go/Java 为主，TS ingester 许可未明不要用。**默认只绑 127.0.0.1 且无鉴权**（任意用户名免密）：远程接入须启动时加 `--http-addr 0.0.0.0:4000` 等参数并配 `--user-provider` 账号体系，只读账号限定库/表；裸开 0.0.0.0 等于任何人可写。HTTP JSON 里时间戳是 epoch 数字、无时区时间按 UTC 解释，时区口径先确认。

## Grafana + 数据源插件

- 多数库有 Grafana 数据源插件（InfluxDB、TDengine、PostgreSQL/TimescaleDB、QuestDB、ClickHouse、VictoriaMetrics、GreptimeDB）；**IoTDB 无官方 Grafana 插件**，走 REST API + 自建后端或社区方案，选型时先说清。
- 流程通用：装插件 → 加数据源填地址/端口/只读凭据 → `Save & Test` → 建面板；版本需匹配。
- 这是"工业时序监控看板"通常**优先比较**的现成方案；Grafana 角色与库账号权限分别配置。

## 数据库驱动（JDBC / Python 等）

- 适合由**服务端**程序发起查询，再把结果以最少字段返回给前端。
- 连接串、账号、密码放服务端配置/秘密管理；前端只调用后端接口，**不直连数据库**。
- 各库用各自官方驱动；不要为了省事把一种库的驱动硬套到另一种库。

## MCP Server（给 Agent 用）

- 多个时序库有社区/官方 MCP server，提供 schema 探索、查询类工具。
- 其权限模型**默认是 advisory（提示性）**，由宿主 Agent 处理审批——这**不能替代**数据库自身的授权。
- 适合**开发期**让 Agent 读 schema、脱敏样本、辅助写查询；**不意味着**生产网站应让访客经 MCP 直连数据库。
- 部署前核对版本、许可、代码、启动参数、监听地址与威胁模型；README 不是安全审计。

## SSH 隧道（能力最宽，最后考虑）

- 先区分：**Agent 连数据库**（走查询工具）≠ **Agent 登录服务器**（执行远程 shell）。
- 已有受控查询 API / Grafana / 专用 MCP 时，优先用最窄能力。
- 若必须用：**只转发指定目标主机和端口**；库账号仍是只读；**隧道本身不构成数据库授权**。
- 由管理员通过可信渠道建立 `known_hosts`，**禁止关闭 host key checking**；用专用非管理员账号与独立密钥。
- 内网无直达时，优先让管理员设计 VPN/堡垒机/受控隧道，**不要为方便把库端口开公网**。

## 每种方式要向管理员确认什么

1. 目标环境（开发/测试/生产）、库类型与版本、主机名、端口、网络路径、方言/模型。
2. 允许读取的**库/表/路径/指标**清单；据此建立**最小权限只读账号或只读 token**。
3. 凭据交付方式（走认可的**秘密管理流程**，不进聊天/仓库/截图/日志）。
4. **工具的确切运行位置**：MCP 是本地 stdio 还是远程 HTTP；从哪台机器发起出站连接。（人类浏览器能连 ≠ MCP 进程能连。）
5. TLS/证书、ACL/VPN、防火墙、DNS、端口可达、日志脱敏、超时与最大返回量。
6. 发布架构：最终网站访客**不继承**开发者/Agent 的授权，后端必须自己做认证与数据过滤。
7. 失败与排障边界：只报告不含秘密的错误摘要，不尝试默认密码、扫端口、猜主机、扩大权限或关闭验证。

## 分环境推进门槛

- **本地假数据**：只做页面布局与交互原型，不连接真实凭据。
- **测试库**：只读账号 + 脱敏样例 + 明确测试时间段；先查 schema/表结构，再有界查询。
- **生产库**：管理员批准连接架构、账号权限、网络和数据范围；默认只读且审计。涉及删除/写入/改结构/改配置/重启时暂停，取得**针对该操作**的授权。
- **生产发布**：由发布负责人确认登录与组织权限、HTTPS、秘密托管、回退、日志与监控。
