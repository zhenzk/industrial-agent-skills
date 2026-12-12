# 使用示例（端到端）

以下示例展示本技能在真实对话里的典型走法。为保护真实环境，示例中的设备路径、表名、bucket、数值、账号均为**虚构占位**，实施时替换为数据负责人确认的真实值。所有示例默认**只读**。
示例覆盖本技能支持的四种时序库（Apache IoTDB / InfluxDB / TDengine / TimescaleDB）；具体方言以用户实际环境为准，不混用。

---

## 示例 1：从一句需求到需求清单（第 1 步）

**用户说：** "我想做一个看板，看某厂泵组最近 24 小时的温度和压力。"

**技能应做：** 不写代码、不连库，先把需求整理成结构化清单，未知项标"待确认"。

**期望输出（节选）：**

```
目标：让值班人员查看 <厂> 泵组最近 24 小时的温度/压力趋势并识别超标设备。
访问角色：维修值班人员（待确认人数、是否需要登录）
数据源：待确认（IoTDB / InfluxDB / TDengine / TimescaleDB / 其他）
设备范围：<厂><产线><泵组>（待确认具体路径 / 表名 / measurement / tag）
指标：
  - 泵出口温度 / 单位 °C / 含义：泵出口实时温度 / 阈值 待确认
  - 泵出口压力 / 单位 kPa / 含义：泵出口实时压力 / 阈值 待确认
统计口径：5 分钟平均（待确认）；显示时区 Asia/Shanghai
刷新频率：待确认；允许延迟 待确认
图表：两条趋势线 + 两个 KPI 卡片 + 时间范围筛选
权限：仅本厂人员可见（具体规则待确认）
待确认问题：数据源类型与版本、模型/表结构、测点真实路径/表名、单位确认人、只读账号、网络方式、目标环境
```

---

## 示例 2：生成并解释树模型 SQL（第 2 步）

**用户说：** "把刚才的指标写成 IoTDB 查询，我要每条都看得懂。"

**技能应做：** 先声明"按 Apache IoTDB V1.3.x 树模型"，逐条给 SQL + 用途 + 口径；路径未确认前用 `<待确认>` 占位，不编造。

```sql
-- 1) 先看这套路径下到底有哪些设备（元数据，只读）
SHOW DEVICES root.<厂>.<产线>.**;

-- 2) 看这些设备有哪些测点及其类型
SHOW TIMESERIES root.<厂>.<产线>.** WHERE dataType=FLOAT;

-- 3) 最近 24 小时，5 分钟平均温度（图表主查询）
SELECT AVG(temperature) AS avg_temp
FROM root.<厂>.<产线>.<泵组>
WHERE time >= 2026-01-01T00:00:00 AND time < 2026-01-02T00:00:00
GROUP BY ([2026-01-01T00:00:00, 2026-01-02T00:00:00), 5m);

-- 4) 最近 24 小时，5 分钟平均压力
SELECT AVG(pressure) AS avg_pressure
FROM root.<厂>.<产线>.<泵组>
WHERE time >= 2026-01-01T00:00:00 AND time < 2026-01-02T00:00:00
GROUP BY ([2026-01-01T00:00:00, 2026-01-02T00:00:00), 5m);

-- 5) 最新读数（KPI 卡片）
SELECT LAST temperature, pressure FROM root.<厂>.<产线>.<泵组>;

-- 6) 缺测用前值填充，超时 10 分钟（状态类测点更宜）
SELECT temperature, pressure
FROM root.<厂>.<产线>.<泵组>
WHERE time >= 2026-01-01T00:00:00 AND time < 2026-01-02T00:00:00
FILL(PREVIOUS, 10m);
```

**解释要点：** 说明每条读什么、时间边界是左闭右开、`GROUP BY` 的窗口含义、`LAST` 取最新点、`FILL(PREVIOUS,10m)` 只在 10 分钟内的缺口用前值补。
**风险提示：** 平均温度 ≠ 设备运行状态；窗口/时区/缺测规则需数据负责人确认。

---

## 示例 2b：换一个库写同样的查询（第 2 步，方言随库变）

**用户说：** "数据其实不在 IoTDB，而在 InfluxDB 2.x，帮我写过去 24 小时每 5 分钟的温度均值。"

**技能应做：** 先确认版本与方言，再给对应查询；**页面与数据服务层不变**，只换查询方言。路径/bucket 未确认用占位。

```flux
// InfluxDB 2.x：Flux 三要素 from + range + filter，管道串联
from(bucket: "<bucket>")
  |> range(start: -24h)
  |> filter(fn: (r) =>
      r._measurement == "<measurement>" and
      r._field == "temperature" and
      r.device == "<device>")
  |> aggregateWindow(every: 5m, fn: mean, createEmpty: false)
  |> yield(name: "mean")
```

**若用户改成 TDengine 3.x：** 给类标准 SQL，注意 `INTERVAL` 不能与 `GROUP BY` 同用：

```sql
SELECT _WSTART, AVG(current) AS avg_temp
FROM <stable>
WHERE ts >= NOW - 1d AND ts <= NOW
INTERVAL(5m)
FILL(PREV);
```

**若用户改成 TimescaleDB：** 给标准 PostgreSQL SQL + `time_bucket()`：

```sql
SELECT time_bucket('5 minutes', time) AS five_min, avg(temperature) AS avg_temp
FROM <hypertable>
WHERE time >= NOW() - INTERVAL '24 hours'
GROUP BY five_min
ORDER BY five_min DESC
LIMIT 288;
```

**解释要点：** 三种方言表达同一需求；`range()` 在 Flux 中必填（天然防无界），TDengine 用 `INTERVAL`，TimescaleDB 用 `time_bucket` + `GROUP BY` + `LIMIT`。**方言不混用**，完整对照见 `@references/tsdb-sql-by-dialect.md`。生成后可用 `@scripts/validate_readonly_sql.py --dialect auto` 做只读有界自查。

---

## 示例 3：用模拟数据做原型（第 4 步，无需真实库）

**用户说：** "先用假数据给我做个原型，我看看样式。"

**技能应做：** 用内置或脚本生成合成数据，产出可本地预览的响应式页面；数据服务独立封装；**不发布**。

- 生成模拟数据（示例命令，路径按项目实际调整）：
  `python scripts/mock_timeseries_generator.py --devices 3 --hours 24 --interval 5m --out data/mock_timeseries.csv`
- 页面包含：设备选择、时间范围、温/压 KPI、两张趋势图、最后更新时间、无数据/加载失败提示；所有数值带单位；时间按指定时区显示。
- 交付时说明：改了哪些文件、如何本地预览（如打开 `index.html` 或启动本地服务）、**哪些数据目前是模拟数据**。

---

## 示例 4：说明接入方式与所需权限（第 3/5 步）

**用户说：** "我要连测试库取数，怎么办？"

**技能应做：** 先列可行方式与各自的门槛，再给推荐，并列出**需要向管理员要什么**。不索要密码。

期望输出会覆盖：

- 方式：REST API / Grafana + 对应数据源插件 / 数据库驱动 / MCP / SSH 隧道 / 现有业务 API（详见 `@references/connection-methods.md`）。
- 每种方式的工具、网络条件、所需权限、风险。
- 推荐：优先只读 REST 或 Grafana；Agent 开发辅助用受限 MCP。
- 需要管理员提供：目标环境、库类型与版本、主机端口、方言/模型（IoTDB tree/table、Flux/InfluxQL 等）、允许的路径/表/bucket、只读账号或只读 token（走秘密管理交付）、TLS/VPN/白名单、超时与行数上限。
- 追问清单：见 `@templates/connection-questionnaire.md`。

---

## 示例 5：只读联调前自查（第 5 步）

**用户说：** "现在连测试库跑一下这两条查询。"

**技能应做：** 先展示将执行的 SQL 与风险，等确认；只跑有界只读查询；结果只展示必要脱敏样本。

```text
准备执行（测试环境，只读，账号已由管理员限定到最小数据范围；以下以 IoTDB 为例，其他库换成对应方言）：
  1. SHOW TIMESERIES root.<厂>.<产线>.** WHERE dataType=FLOAT;   -- 元数据，无数据泄漏
  2. SELECT AVG(temperature) FROM root.<厂>.<产线>.<泵组> ... GROUP BY ([...), 5m) LIMIT 288;
预计返回：≤288 行聚合值；不返回原始高频采样。
不会执行任何 INSERT/UPDATE/DELETE/CREATE/ALTER/DROP 或 shell。
请确认后我再执行。
```

---

## 示例 6：上线前验收（第 6 步）

**用户说：** "上线前帮我检查一下。"

**技能应做：** 按 `@templates/acceptance-checklist.md` 逐项检查，输出**已通过 / 失败 / 未执行**三部分，每项给证据与建议修复文件；**不得把未执行写成通过**，不运行破坏性 SQL，不发布。

**期望输出结构：**

```
已通过：
  - 单位、时区、时间窗口经数据负责人确认（证据：指标字典 verified_on=2026-01-05）
  - 无数据/加载失败有明确提示（证据：截图/测试记录）
失败：
  - 越权组织用户仍能看到其它厂设备（证据：用测试角色复现）→ 建议修复：后端按组织过滤（app/api/query.py）
未执行：
  - 生产发布与回退演练（等待发布负责人）
仍需人工配置：数据源只读账号/只读 token、查询接口启用、Grafana 数据源插件、发布域名与 HTTPS
```

---

## 交付状态用词（务必区分）

**已生成 → 已预览 → 已连测试库 → 已发布**是四种不同状态。报告时说明**真实完成到哪一步**，不要把"生成了页面"说成"已上线"。
