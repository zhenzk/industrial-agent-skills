# ThingsBoard 作为数据源/平台：操作要点

ThingsBoard 是开源物联网平台（设备接入、遥测存储、规则引擎、告警、拖拽仪表盘、多租户一体）。
本页讲"看板要从 ThingsBoard 取数、或评估要不要用它"时怎么做；**安全口径与本技能四条底线一致**：
默认只读、最小权限；设备 Access Token 是写入凭据，绝不进聊天/前端/仓库；RPC 下发属写操作，
必须先取得针对该具体操作的明确授权。端点与字段细节以官方文档为准（链接见文末）。

## 先分清：它和自研看板的分工

| 场景 | 倾向 |
| --- | --- |
| 设备接入协议杂（MQTT/HTTP/CoAP/LwM2M）、要多租户隔离、要规则链快速拼业务 | 用 ThingsBoard 做接入与规则告警层 |
| 2.5D 等距仿真图元、与现有业务系统（如芋道）集成、ISA-101/18.2 定制呈现、单二进制内网部署 | 自研看板，ThingsBoard 仪表盘替代不了 |
| 两者都有 | ThingsBoard 接设备与告警，自研看板经 REST/WebSocket 订阅其遥测做呈现 |

版本：CE 社区版开源自托管（核心 Apache-2.0，仓库多许可混合，商用部署前读 LICENSE 原文）；
PE 专业版在 CE 之上加集成、报表、移动端、白标等企业功能。先用 CE 验证设备模型与规则链，
确有 PE 独占功能刚需再采购，不要反过来。

## 实体模型（先懂这几个词）

- 层级：系统管理员 → 租户（Tenant）→ 客户（Customer）；设备（Device）与资产（Asset）归属租户，可分配给客户。
- 设备有类型与凭据；资产是逻辑实体（车间、产线、冷库），不直接连网。
- 实体关系（Contains / Manages / Uses 等）做工厂层级建模，仪表盘别名可按关系展开。
- 操作顺序：建租户 → 建资产层级 → 建设备并分配 → 建关系 → 配规则链 → 建仪表盘。

## 设备接入（写入侧，本技能只做规划与核对）

每台设备一个 Access Token：MQTT 用户名填 token（密码空），HTTP 路径带 token。
**token 泄露等于设备被冒充，按密钥管理，绝不发到聊天里。**

| 用途 | MQTT 主题 |
| --- | --- |
| 上报遥测 | `v1/devices/me/telemetry`，payload JSON，如 `{"temperature": 4.0}`，可带 ts |
| 上报属性 | `v1/devices/me/attributes`（client 属性） |
| 订阅属性更新 | 订阅 `v1/devices/me/attributes` + 请求主题拉取 shared 属性 |
| RPC 请求（平台→设备） | 订阅 `v1/devices/me/rpc/request/+` |
| RPC 响应（设备→平台） | 发布 `v1/devices/me/rpc/response/{requestId}` |
| 网关模式 | `v1/gateway/telemetry` 等，一台网关代多台子设备上报 |

HTTP 上报：`POST /api/v1/{accessToken}/telemetry`、`/attributes`，body 为 JSON。
防错点：遥测时间戳用毫秒 epoch；批量上报用数组形态；断线重连补报带原始 ts，否则历史曲线错位。

## 遥测与属性（最容易选错）

- **遥测（Telemetry）**：时序数据（温度、压力），带时间戳，可查历史与聚合——看板趋势读它。
- **属性（Attributes）**：键值状态，分 client（设备上报）/ shared（平台下发配置）/ server（平台侧）三域；最新值语义，不是时序。
- 选错的代价：高频测点放属性会丢历史；配置放遥测会让下发语义混乱。先与数据负责人确认每个测点的归属。
- 历史查询聚合：REST 查时序时指定起止、interval 与聚合函数（AVG/MIN/MAX/SUM/COUNT），单曲线点数受控，与降采样同一口径。

## 只读取数（看板侧，默认路径）

1. 登录拿 JWT：`POST /api/auth/login` → 后续请求头 `X-Authorization: Bearer {token}`；token 过期走 refresh。
   **JWT 只在服务端持有**，用只读角色账号，不要用租户管理员账号给看板取数。
2. 遥测查询：`/api/plugins/telemetry/DEVICE/{deviceId}/values/timeseries`
   （keys、startTs、endTs、interval、agg）；时间参数一律毫秒 epoch，范围与点数有界。
3. 属性读取：`/api/plugins/telemetry/DEVICE/{deviceId}/values/attributes/{scope}`。
4. 告警查询：`/api/alarm/...` 系列端点（确认/清除是写操作，需授权，不要默认执行）。
5. 设备清单：`/api/tenant/devices` 等，注意分页参数 pageSize/page 别漏。

防错点：JWT 按租户权限隔离，跨租户查不到不是 bug；先小样本核对设备 ID 与遥测键名再连页面；
键名、单位、时区未知标"待确认"，不编造。

## 告警与规则链（规划时要核对）

- 告警由规则链告警节点按条件（阈值、持续时间、表达式）创建，带类型与严重级别
  （CRITICAL/MAJOR/MINOR/WARNING/INDETERMINATE）；生命周期：活跃 → 确认 → 清除，确认与清除是两个动作。
- 防抖：阈值条件加持续时长或回差，避免临界抖动刷告警；同设备同类型告警合并更新而非无限新建。
- 规则链：消息沿节点连线流动（过滤、转换、告警、外部调用、保存遥测/属性、RPC 回设备）。
  脚本节点做空值与类型防御；改字段名同步下游节点与仪表盘数据键；调试 debug 上线必须关。
- 版本管理：规则链与仪表盘可导出 JSON 进 Git；改生产规则链前先导出备份。
- 冷链口径示例：低温酸奶冷藏 **2–6℃**（不是 -16℃）；阈值写进告警条件并显式标注，先与业务确认。

## 仪表盘与 widget（用它自带看板时）

- 组成：仪表盘 → 状态（state，多页）→ widget；widget 绑实体别名 + 数据键 + 时间窗口与聚合。
- 别名按关系展开最省维护（工厂层级）；聚合与降采样在数据源层配，别把原始点全拉到浏览器。
- 导出 JSON 迁移环境后，别名引用的实体 ID 跨环境不同，逐个核对绑定再上线。

## 部署与安全核对

- 评估/中小规模：Docker 单机 + 内置 PostgreSQL 先跑通；生产用外部 PostgreSQL（或 TimescaleDB 做时序优化），
  大规模再上微服务 + Kafka + Cassandra。
- 默认账号密码必改；设备 token 按台发放；对外只暴露必要端口（MQTT 1883/8883、HTTP 8080 经网关）。
- 备份：数据库备份 + 规则链/仪表盘 JSON 导出进 Git；升级前看官方升级说明。

## 官方资源（细节查原文）

- 官网与 CE/PE 对比：`https://thingsboard.io/`
- 官方文档：`https://thingsboard.io/docs/`
- REST API 参考：`https://thingsboard.io/docs/reference/rest-api/`
- MQTT API 参考：`https://thingsboard.io/docs/reference/mqtt-api/`
- 规则引擎：`https://thingsboard.io/docs/user-guide/rule-engine/`
- 仪表盘：`https://thingsboard.io/docs/user-guide/dashboards/`
- GitHub 主仓（许可读 LICENSE 原文）：`https://github.com/thingsboard/thingsboard`
