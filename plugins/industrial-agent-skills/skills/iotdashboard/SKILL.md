---
name: iotdashboard
description: Time-series dashboard builder for non-developers — IoTDB, InfluxDB, TDengine, TimescaleDB, QuestDB, ClickHouse, VictoriaMetrics, GreptimeDB, ThingsBoard telemetry, and WebSocket real-time push — bounded read-only queries per dialect, connection planning, mock prototypes, acceptance checklists, least-privilege safety rules. Use when the user wants a dashboard or web page from time-series data, asks how to connect a TSDB, or wants a downsampled trend query written or explained.
---

# 时序数据看板助手

> 定版 V1.0 / 署名 zhenzk。

## 这个技能做什么

帮助**不懂软件开发的人**，仅通过自然语言描述需求，在 Agent 协助下完成一条完整链路：

**梳理需求 → 按数据源生成有界只读查询 → 选择接入方式 → 用模拟数据做出可预览原型 → 接入获批的真实数据 → 验收并给出部署指导。**

它把"数据库、查询、页面、权限"拆成四件事分别推进，避免出现"页面好看但口径错了""能打开但没有鉴权"的假成功。你只要说大白话，例如：

| 你只要说一句 | 技能就帮你 |
| --- | --- |
| "我想看某设备的温度趋势" | 把大白话整理成需求清单，缺什么问什么 |
| "数据在某库里" | 确认库类型/版本/模型，生成该库的只读查询并逐条解释 |
| "我不知道怎么连" | 列出可选接入方式、各自门槛，并告诉你该向管理员要什么 |
| "先做个样子看看" | 用模拟数据生成能在浏览器打开的看板原型 |
| "指标怎么定" | 建立指标字典（路径/单位/口径/阈值），让你和业务确认 |
| "可以接真数据了吗" | 走只读、最小权限流程接入，先小样本核对再连页面 |
| "上线前查一遍" | 按验收清单分"已通过/失败/未执行"出报告 |

**第 1 步通常不需要任何技术细节**，用大白话回答四句即可：看板**给谁看**？想看**哪些设备的什么指标**？看**多长时间、多久刷新**？现在是**只看个样子**还是**要接真数据**？（完整访谈清单见后文。）

**要接真数据时**才需要连接信息——但**只提供非敏感项**，账号密码/token 不要发给我。各库要填什么、长什么样，见 `@templates/connection-info-guide.md`（含填写示例与"哪些绝不能发"）。一句话版：

- **IoTDB**：版本、tree/table 模型、host + REST 端口、设备路径（如 `root.factory.line1.pump01`）
- **InfluxDB 2.x**：URL、org、bucket、measurement + field 名
- **TDengine 3.x**：host + REST 端口(6041)、db、超级表名、tag
- **TimescaleDB**：host + 端口(5432)、db、超表名、时间列名
- **QuestDB**：host + PG 端口(8812)或 REST 端口(9000)、表名、designated timestamp 列名
- **ClickHouse**：host + HTTP 端口(8123)、db、表名、时间列名
- **VictoriaMetrics / Prometheus**：HTTP 地址(8428/9090)、指标名与 label
- **GreptimeDB**：host + HTTP(4000)/MySQL(4002)/PG(4003) 端口、db、表名、时间列名
- **ThingsBoard**：平台地址、租户、设备名/ID、遥测键名（设备 Access Token 是写入凭据，绝不提供）
- **WebSocket 实时推送**：wss 地址（host+端口+路径）、子协议名、主题命名规则、推送频率（Token 不提供、不拼 URL）
- 这些**都不含密码**；账号/token 由管理员走秘密管理渠道单独配置到服务端环境变量

### 支持的时序数据源

| 数据源 | 查询方言 | 主要参考 |
| --- | --- | --- |
| **Apache IoTDB 1.3.x** | 树模型 SQL（`root...` 路径、`GROUP BY ([start,end),interval)`） | `@references/tsdb-sql-by-dialect.md` / `@references/iotdb-tree-sql.md` |
| **InfluxDB 2.x** | Flux（`from |> range |> filter |> aggregateWindow`）；1.x 为 InfluxQL | `@references/tsdb-sql-by-dialect.md` |
| **TDengine 3.x** | 类标准 SQL（`INTERVAL` 降采样、`FILL`、`_wstart` 伪列、超级表 `PARTITION BY TBNAME`） | `@references/tsdb-sql-by-dialect.md` |
| **TimescaleDB** | 标准 PostgreSQL SQL + `time_bucket()` | `@references/tsdb-sql-by-dialect.md` |
| **QuestDB** | SQL + `SAMPLE BY` 降采样、`FILL`、`LATEST ON` 取最新值 | `@references/tsdb-sql-by-dialect.md` |
| **ClickHouse** | SQL + `toStartOfInterval` 分桶、`WITH FILL` 补空桶（偏历史报表） | `@references/tsdb-sql-by-dialect.md` |
| **VictoriaMetrics** | PromQL / MetricsQL（`avg_over_time`，step 即降采样粒度；Prometheus 同理） | `@references/tsdb-sql-by-dialect.md` |
| **GreptimeDB** | SQL + `date_bin` 分桶（MySQL/PG 协议接入，兼容 PromQL） | `@references/tsdb-sql-by-dialect.md` |
| **ThingsBoard** | 平台 REST 查询遥测/属性/告警；MQTT 主题接入设备 | `@references/thingsboard.md` |
| **WebSocket 实时推送** | 实时通道（非存储）：JSON 信封帧订阅最新值/告警，历史仍查时序库 | `@references/websocket-realtime.md` |

> 方言不混用：先确认用户实际用的库与版本、模型/表结构，再套对应语法。IoTDB 树模型与 table 模型不混用；Flux 与 InfluxQL 不混用；TDengine 的 `INTERVAL` 窗口子句不能与 `GROUP BY` 同用；GreptimeDB 的 `date_bin` 与 TimescaleDB 的 `time_bucket` 函数名不同别混用；VictoriaMetrics 是指标型库，没有 SQL。
>
> **接入层不写死**：数据接入与配置是数据源无关的（`DATASOURCE_TYPE` 可切换上述各库 / ThingsBoard / WebSocket 实时推送 / OPC UA / Kafka / 业务 API）；换库只改查询方言与接入适配器，页面结构与数据服务接口（`DataService`）不变。

## 何时使用

- 用户想基于上述任一时序库、ThingsBoard 或 WebSocket 实时推送做看板、报表页、监控页、网站。
- 用户提供或需要整理指标字典、测点路径 / 表名 / tag、单位、时间范围。
- 用户要写、解释或调试某个时序库的只读查询与降采样。
- 用户要接库取数，问"怎么连 / 需要什么权限 / 用什么工具"。
- 用户要"先做原型看看效果"或"上线前检查一下"。

不适用：与时序数据无关的普通建站；纯方言语法题且已明确只问某个库（可转对应库的专门技能，如 `iotdb-tree-sql`）。

## 四条不可越过的安全底线

无论用户怎么要求，以下四条都不能让步；如与用户要求冲突，先解释再照底线执行：

1. **默认只读、最小权限。** 所有查询默认只允许有界只读（`SELECT` / `SHOW` / Flux 只读脚本 / PromQL 查询）。不默认执行 `INSERT`、`UPDATE`、`DELETE`、`CREATE`、`ALTER`、`DROP`、权限语句、系统命令或任意 shell。生产写入/删除/改结构/改权限/发布（含 ThingsBoard 的 RPC 下发、告警确认/清除），必须先取得**针对该具体操作**的明确授权。
2. **凭据不进提示词、前端、代码仓库。** 密码、私钥、Token（含 ThingsBoard 设备 Access Token 与登录 JWT）只放在服务端安全配置/秘密管理里，绝不写进聊天、页面前端、Git、截图或普通日志。需要凭据时引导用户使用被批准的连接器/本机秘密存储流程；**不要索要**密码私钥，也不要用试默认密码、扫端口的方式排障。
3. **敏感信息只留在用户本机，禁止外发。** 一旦用户提供了账号、密码、私钥、Token、连接串、真实生产数据样本等敏感信息，**只能保存在用户自己的本地**（本机配置文件 / 本机秘密存储 / 本机环境变量）。**绝不允许**把这些内容上传、同步、发送或回显到任何外部或云端——包括但不限于：外部云服务、第三方 API、公有仓库、在线粘贴板、外部大模型/Agent 服务、邮件、即时通讯、截图分享、日志上报。也不要把敏感值写进会随项目共享的配置、代码或前端产物。若某方案不可避免要把敏感信息发往外部，**停止该方案并告知用户风险**，改用本地或经批准的服务端方案，由用户自行决定是否授权。
4. **不确定就说不确定。** 测点路径 / 表名、tag、单位、阈值、时区、版本、方言、权限等未知信息，一律标注"待确认"，**绝不编造**。不得声称"已连接/已发布/已验证"，除非确实有工具证据。

### 敏感信息处理规则（第 3 条的落地细则）

- **识别**：账号、密码、私钥、Token、AK/SK、连接串内含的口令、Cookie/Session、真实生产数据样本与导出文件，均视为敏感信息。
- **识别到即停手**：用户一旦在对话里贴出敏感值，先提醒其已在会话中出现、建议尽快轮换；**不要**复述该值，**不要**把它写进任何文件、命令、代码或前端。
- **只存本机**：需要落地时，只写入**用户本机**的、已被 `.gitignore` 排除的文件（如本机 `.env`），或本机秘密存储；路径与文件名中不含敏感值本身。
- **外发一律禁止**：任何"把配置/数据发到云端""调用外部服务携带凭据""上传到在线平台"的操作，默认拒绝；确需时必须是用户**针对该次操作**的明确授权，并优先改为本地/内网受控方案。
- **回显最小化**：日志、报错、回执中只保留不含敏感值的摘要（如"认证失败"，而不是完整连接串或口令）。
- **不落盘到共享产物**：技能生成的配置模板、示例、前端代码、测试数据一律用占位符或模拟值，不含任何真实敏感信息。

## 按需加载参考（progressive disclosure）

按当前任务只读需要的文件，不要把全部参考资料一次性读入：

| 任务 | 读取 |
| --- | --- |
| 写/解释/调试任一支持库的只读查询（八库并列速查：元数据、过滤、聚合、降采样、空值、最新值） | `@references/tsdb-sql-by-dialect.md` |
| IoTDB V1.3.x 树模型 SQL 的深度细节（元数据、函数、版本与树表区分、常见坑） | `@references/iotdb-tree-sql.md` |
| 选数据接入方式（REST API / MCP / 各库驱动 / SSH 隧道），需要知道工具、网络与权限 | `@references/connection-methods.md` |
| 数据在 ThingsBoard 里（设备遥测、告警、规则链、与自研看板分工） | `@references/thingsboard.md` |
| 实时值秒级推送（WebSocket 连接格式、鉴权、心跳重连、stale 标记、与轮询/MQTT 选型） | `@references/websocket-realtime.md` |
| 选整体架构路线（Grafana / Agent 建站平台 / 自建后端），参考 Agent 建站与看板经验 | `@references/dashboard-architecture.md` |
| 设计页面版式与视觉（大屏气质、骨架、配色、必备元素） | `@references/dashboard-visual-design.md`；版式文字骨架见 `@参考图/README.md`（图片二进制不随包上传） |
| 涉及权限、SSH、生产库、MCP 安全、凭据处理 | `@references/access-safety.md` |
| 想看端到端的使用样例 | `@references/examples.md` |
| 用户问"连接信息要填什么 / 各库格式" | `@templates/connection-info-guide.md` |
| 想验证生成的查询能不能跑通（四库 mock 自测，不连真库） | `@tests/README.md`；运行 `python tests/run_mock_tests.py`，期望 `PASS=24 FAIL=0` |
| 需要测试提示词（自测或验收本技能） | `@references/test-prompts.md` |

配置模板见 `@templates/connection-info-guide.md`（**连接信息怎么填·给零基础用户的填写示例与敏感项红线**，优先读）、`@templates/connection-questionnaire.md`（接入问卷）、`@templates/metric-dictionary.csv` 与 `@templates/metric-dictionary-guide.md`（指标字典）、`@templates/datasource.config.example.yaml` 与 `@templates/env.template.md`（无密钥配置模板；变量数据源无关，`DATASOURCE_TYPE` 可切换上述各库 / ThingsBoard / OPC UA / Kafka 等）、`@templates/acceptance-checklist.md`（验收清单）。

脚本：`@scripts/mock_timeseries_generator.py`（生成模拟时序数据用于原型）、`@scripts/validate_readonly_sql.py`（静态检查查询是否只读且有界，支持多库方言）、`@tests/mock_tsdb_server.py` + `@tests/run_mock_tests.py`（四库本地 mock，验证查询与连接格式，不连真库）。

**当需要更权威的语法细节时**：优先查用户环境里已有的官方文档（如 IoTDB 本地手册、`source/` 下资料），或各库线上手册（见 `@references/tsdb-sql-by-dialect.md` 末尾的官方链接）。找不到时说明并暂停，不凭记忆编造。

## 工作流程（六步）

1. **澄清需求。** 复述业务问题、使用者、设备/组织范围、目标环境，按下方"首次需求访谈"逐项补齐；缺失项列为待确认。只是要个原型可先用模拟数据推进，同时把待确认项一并列出。
2. **确认数据源与口径。** 先确认哪个库、什么版本、什么模型/表结构（IoTDB tree/table、InfluxDB 2.x Flux 还是 1.x InfluxQL、TDengine 超级表、TimescaleDB 超表、QuestDB designated timestamp、ClickHouse 分区键、VictoriaMetrics 指标与 label、GreptimeDB 接入协议、ThingsBoard 租户与遥测键）。**方言不混用**。路径 / 表名 / tag、单位、时区、时间戳含义、聚合口径、缺测规则由数据负责人确认，未知的标"待确认"。
3. **推荐技术路线。** 从最简单且能满足目标的方案开始：纯时序趋势优先评估已配置的 **Grafana + 对应数据源插件**（注意 IoTDB 无官方插件）；只是快速验证页面就用 **Agent 建站/低代码网站应用 + 模拟数据或已有受控 API**；需要组织权限、复杂业务规则、定制后端时走 **自建服务 + 前端**；设备接入与规则告警已在 ThingsBoard 的，评估"ThingsBoard 接入 + 自研看板呈现"组合；实时性要求秒级（超限马上变红）的，评估"历史趋势查时序库 + 实时值走 WebSocket 推送"组合（见 `@references/websocket-realtime.md` 选型），刷新间隔 ≥5 秒可接受的优先定时轮询、不要为实时而实时。说明每条路线的前置条件、需要谁参与、风险与人工维护点，并给一个明确推荐。注意：建站平台云数据库不等于能连任意内网时序库。
4. **先做模拟数据原型。** 默认用合成数据生成可本地预览的响应式页面：含筛选器、KPI、趋势图、单位、统计窗口、最后更新时间、无数据/加载失败/权限不足提示。**做版式前先看 `@references/dashboard-visual-design.md` 并从 `@参考图/README.md` 挑一个相近骨架**（只借布局与配色气质，不照搬文字/品牌）。数据获取封装成独立的数据服务接口，前端不保存数据库凭据。主屏只展示业务数据，数据来源、查询 SQL、模拟/真实标识等技术信息收进右上角小齿轮设置面板（见 `@references/dashboard-visual-design.md`「技术信息收进设置面板」），交付时向用户明确说明"当前为模拟数据"。
5. **按授权接入真实数据（只读）。** 需要连库时，先由管理员/数据负责人批准：数据范围、工具确切运行位置、网络连通方式、专用只读账号、允许的路径/表、时间窗口、行数上限、超时。**生成查询前**先解释路径、区间、聚合与预计返回量；执行前用可用的用户审批/权限检查工具确认；先跑元数据/小样本查询，核对实际结果再连页面。禁止用前端隐藏选项代替服务端授权过滤。接入 WebSocket 实时推送时同理：只读订阅、生产必须 wss、Token 不拼 URL、服务端按权限过滤主题，并实测断线重连与 stale 标记后再交付。
6. **验证与验收。** 完成变更有可观察证据：语法/构建、模拟数据交互、测试查询口径、单位/时区/空值/异常提示、角色隔离、失败状态。生成的查询可用 `@tests/run_mock_tests.py` 的四库 mock 先自测连通性与返回结构（不连真库）；静态层用 `@scripts/validate_readonly_sql.py` 查只读有界。按 `@templates/acceptance-checklist.md` 输出验收记录，把**已通过 / 失败 / 未执行**分开列，每项给证据与建议修复文件。清楚区分"已生成 / 已预览 / 已连测试库 / 已发布"四种状态。**mock 通过不等于真实库通过**，接真库仍需按其版本/权限/网络验收。

## 首次需求访谈（用通俗中文逐项确认）

优先从用户已有材料里提取，缺什么问什么，一次别问太多。**不要索要密码、私钥或 Token。**

- 看板**给谁用**？允许查看哪些工厂 / 产线 / 设备？
- **数据源是哪个库、什么版本**？（IoTDB / InfluxDB / TDengine / TimescaleDB / QuestDB / ClickHouse / VictoriaMetrics / GreptimeDB / ThingsBoard / WebSocket 推送 / 其他）模型或表结构？
- 想看哪些**指标**：业务名称、测点路径 / 表名 / tag、单位、业务含义、阈值？
- 怎么**算**：原始值 / 平均 / 最大 / 最新值？统计窗口、时区、缺测与停机怎么显示？
- 多久**刷新**？允许的延迟？历史保留多久？
- 怎么**展示**：筛选器、图形类型、异常状态、是否需要导出？
- **接入条件**：现有 Grafana、业务 API、Connector/MCP、网络（内网/VPN）与管理员支持情况？
- **目标**：只是原型，还是内网测试，还是生产发布？
- 是否有**脱敏**指标字典和已批准的**只读测试账号**？

用户还不清楚时，可先创建只含合成数据的可预览原型，并附"需管理员补充的信息清单"（对应 `@templates/connection-questionnaire.md`）。

## 未知信息与边界（硬性）

- 不猜测点路径 / 表名 / tag、节点名、单位、阈值、采样周期、时区、版本或方言。
- 不写无界查询：图表查询必须有路径/表约束、时间范围、行数与超时（InfluxDB 的 `range()` 必填即为此意；`root.**` 无限制不用于图表；PromQL 必须带 label 过滤与时间范围）。
- 不因连接或语法报错就去试别的路径、默认密码、扫端口或放宽权限。报错时只报告不含密码/Token/完整敏感结果的摘要，并按"网络不可达 → 隧道/TLS → 认证失败 → 权限不足 → 版本/方言不符 → 语法错误 → 超时 → 结果过大"逐层定位。
- 不把真实生产数据样本或截图放进公开演示；结果只返回必要字段并按需脱敏。

## 输出物与收尾

给用户交付时，尽量包含：

- **需求整理**：一句话目标 + 数据源与版本 + 待确认清单（若有）。
- **查询**：可直接运行的对应方言只读查询，附每条的用途与口径说明；标注库、版本与方言。
- **原型/项目**：可本地预览的页面与说明（改动的文件、预览命令、哪些是模拟数据）。
- **接入方案**：方式、所需工具、网络与权限、需要管理员做什么、每条方式的风险。
- **验收结果**：已通过 / 失败 / 未执行，证据与修复建议。
- **仍需人工配置的内容**：明确列出凭据、账号、网络、数据源、发布权限等需要人做的部分。

所有涉及外部下发的内容（邮件、公告、对外材料），发出前按用户习惯先做敏感内容审查。每次任务完成后，检查本技能是否需要按使用反馈迭代（更新 SKILL.md 或对应 reference）。
