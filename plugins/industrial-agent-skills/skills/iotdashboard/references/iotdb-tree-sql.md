# IoTDB V1.3.x 树模型 SQL 速查（技能参考）

本页是技能辅助索引，**不替代** Apache IoTDB V1.3.x SQL 手册。先确认服务器版本和模型，再给 SQL。
本地权威原文（若有）：`SQL-Manual/SQL-Manual.md`、`Basic-Concept/Query-Data.md`、`SQL-Manual/Function-and-Expression.md`、`SQL-Manual/Operator-and-Expression.md`。
线上手册：https://iotdb.apache.org/zh/UserGuide/V1.3.x/SQL-Manual/SQL-Manual.html

## 第 0 步：先确认三件事（不确认就不写正式 SQL）

1. **版本**：`SHOW VERSION` / 查看运维语句确认实际版本。示例按 V1.3.x 代入；版本不同就说"语法可能有差异"并暂停核对。
2. **模型**：tree 还是 table。
   - Tree 模型：层级路径以 `root` 开头，如 `root.factory.lineA.pump01.temperature`；用 `GROUP BY ([start, end), interval)`。
   - Table 模型：有 database / table / tag / 列标识，用 `date_bin(interval, time)` 等。
   - **不要把 table 模型的 `date_bin`、列名写法混进树模型 SQL**；反之亦然。
3. **方言来源**：Apache 社区版与厂商版（文件名常带 `timecho`）能力不同。引用厂商版专属 API 前必须核对许可证、部署版本与适用范围，不能不加核验地混用。

树模型路径中 `*` 匹配**一层**，`**` 递归匹配**多层**；标识符含特殊字符或非 ASCII 时用反引号包裹，并**原样保留大小写与非 ASCII 名称**。

---

## 一、元数据（只读，先获批限定路径）

```sql
SHOW DATABASES;                      -- 数据库（原存储组）列表
SHOW DATABASES root.factory.*;       -- 限定前缀
SHOW TIMESERIES root.factory.**;     -- 时间序列
SHOW TIMESERIES root.factory.** WHERE dataType=FLOAT;
SHOW DEVICES root.factory.**;        -- 设备（等价于 SHOW DEVICES 的全量时用 root.**）
SHOW DEVICES root.factory.** WHERE device contains 'pump';
COUNT TIMESERIES root.factory.**;    -- 统计序列数量
COUNT DEVICES root.factory.**;       -- 统计设备数量
SHOW CHILD PATHS root.factory;       -- 查看某个层级下的子路径
```

用途：图表开发前**先看有哪些设备和测点**，用真实返回值确定路径，而不是猜节点名。
`COUNT TIMESERIES root.** GROUP BY LEVEL=1` 等层级统计见 SQL-Manual「元数据操作」。

---

## 二、查询（有界只读）

按明确时间窗读取已确认测点，并**限制返回行数**：

```sql
SELECT temperature, pressure
FROM root.factory.lineA.pump01
WHERE time >= 2026-01-01T00:00:00 AND time < 2026-01-01T01:00:00
ORDER BY time DESC
LIMIT 100;
```

- 时间窗：[start, end) 左闭右开；可用 `> / >= / < / <= / =` 组合，或 `(t1, t2]` 形式的区间。
- 多设备、按设备成行：加 `ALIGN BY DEVICE`；不需要按设备对齐时用 `DISABLE ALIGN`。
- 行分页用 `LIMIT` / `OFFSET`；**列（序列）分页**用 `SLIMIT` / `SOFFSET`。
- 排序：`ORDER BY time DESC`；设备对齐模式下可 `ORDER BY device ASC, time ASC`。
- 最新点：`SELECT LAST temperature, pressure FROM root.factory.lineA.pump01;`（可带 `WHERE time >= ...`；`ORDER BY TIMESERIES DESC`）。

```sql
-- 跨设备，按设备对齐
SELECT temperature, pressure FROM root.factory.lineA.*
WHERE time >= 2026-01-01T00:00:00 AND time < 2026-01-02T00:00:00
ALIGN BY DEVICE;

-- 值过滤 / 模糊 / 判空
SELECT temperature FROM root.factory.lineA.pump01 WHERE temperature > 36.5;
SELECT temperature FROM root.factory.lineA.pump01 WHERE temperature BETWEEN 36.5 AND 40;
SELECT * FROM root.factory.lineA.pump01 WHERE temperature IS NULL;   -- 或 IS NOT NULL
```

---

## 三、聚合与降采样

**单窗口聚合**：

```sql
SELECT COUNT(temperature), AVG(temperature), MAX_VALUE(pressure)
FROM root.factory.lineA.pump01
WHERE time >= 2026-01-01T00:00:00 AND time < 2026-01-02T00:00:00;
```

**分段分组聚合（降采样，图表默认形状）**：

```sql
-- 固定窗口
SELECT AVG(temperature) FROM root.factory.lineA.pump01
GROUP BY ([2026-01-01T00:00:00, 2026-01-02T00:00:00), 5m);

-- 带滑动步长（step < window 可重叠）
SELECT AVG(temperature) FROM root.factory.lineA.pump01
GROUP BY ([2026-01-01T00:00:00, 2026-01-02T00:00:00), 3h, 1d);
```

**其它分段方式**（按需，语法以手册为准）：按层级 `GROUP BY LEVEL = 2`、按标签 `GROUP BY TAGS(city)`、
差值分段 `GROUP BY VARIATION(sensor[, delta])`、条件分段 `GROUP BY CONDITION(pred, KEEP>=2)`、
会话分段 `GROUP BY SESSION(interval)`、点数分段 `GROUP BY COUNT(expr, size)`。

**聚合结果过滤**：`HAVING`，例如 `HAVING avg(temperature) > 30`；可与 `ALIGN BY DEVICE` 同用。
注意手册明确列出的**不合法**写法（如 `HAVING s1 > 1`、聚合与原始列在同一 select 混用），照报错修正。

**不要**把原始列与聚合函数放在同一个 `SELECT` 里（如 `SELECT s1, COUNT(s1)` 不支持）；需要时拆成两条（原始 + 聚合）或分步查询。

---

## 四、空值处理（FILL）

```sql
FILL ( PREVIOUS | LINEAR | constant (, interval=DURATION_LITERAL)? )
```

```sql
-- 前值填充，带 2 分钟超时阈值
SELECT temperature, status FROM root.sgcc.wf03.wt01
WHERE time >= 2026-01-01T00:00:00 AND time <= 2026-01-01T01:00:00
FILL(PREVIOUS, 2m);

-- 线性插值
SELECT temperature FROM root.sgcc.wf03.wt01 WHERE time >= ... FILL(LINEAR);
-- 常量填充（数值 / 布尔）
SELECT status FROM root.sgcc.wf03.wt01 WHERE time >= ... FILL(true);
```

选法原则：`PREVIOUS` 适合**状态类/阶跃类**（如开关状态）；`LINEAR` 适合**连续数值**且插值在业务上有意义时；常量填充只在缺失含义明确时使用。
**降采样不能替代业务口径确认**——例如"平均温度"不等于"设备运行状态"。

---

## 五、常用函数（选择，完整见 Function-and-Expression.md / Operator-and-Expression.md）

| 类别 | 代表函数 | 说明 |
| --- | --- | --- |
| 聚合 | `COUNT` `SUM` `AVG` `MAX_VALUE` `MIN_VALUE` `FIRST_VALUE` `LAST_VALUE` `EXTREME` | 多数聚合忽略 null；`COUNT`/`COUNT_IF` 是特例 |
| 条件聚合 | `COUNT_IF(predicate, keep [, 'ignoreNull'='false'])` | 如 `COUNT_IF(status=1, 3)` 统计连续满足的行 |
| 时间/窗口 | `MAX_TIME` `MIN_TIME` `TIME_DURATION` | 常用报警/持续时长 |
| 算术/数学 | `SIN` `COS` `ROUND` `ABS` 等 | 原始查询里可嵌套 |
| 选择函数 | `TOP_K` `BOTTOM_K` | `k` 为正且 ≤ 1000，如 `TOP_K(temperature, 'k'='5')` |
| 区间查询 | `ZERO_COUNT` `NON_ZERO_COUNT` `ZERO_DURATION` `NON_ZERO_DURATION` | 停机/零值识别 |
| 趋势/差分 | `DIFF` `DERIVATIVE` `DIFFERENCE` `TIME_DIFFERENCE` `NON_NEGATIVE_*` | 变化率、突变量 |
| 类型转换 | `CAST(s1 AS INT32)` | 展示/计算前统一类型 |

```sql
-- 条件计数：每 5 分钟统计"运行"状态点数
SELECT COUNT_IF(running, 1) FROM root.factory.lineA.pump01
GROUP BY ([2026-01-01T00:00:00, 2026-01-02T00:00:00), 5m);

-- 极值选择
SELECT TOP_K(temperature, 'k'='5') FROM root.factory.lineA.pump01;

-- 工程量换算后展示
SELECT temperature * 1.8 + 32 AS temperature_f FROM root.factory.lineA.pump01 WHERE time >= 2026-01-01T00:00:00;
```

**写入类（本技能默认不做，仅讲解）**：`INSERT INTO root.sg.d1(time, s1, s2) VALUES (1, 10, 20)`（对齐序列加 `ALIGNED`）。
`SELECT ... INTO ...` 会**写回**派生数据，属写操作，须单独授权。

---

## 六、查询前自查（每次生成 SQL 都过一遍）

- [ ] 路径是否由**字典 / 数据负责人**确认？测点是否真实存在（先用 `SHOW TIMESERIES`/`SHOW DEVICES` 核）？
- [ ] 是否有**开始与结束时间**？有没有默认时间窗兜底？
- [ ] 是否限制**返回行数、超时、曲线数量**？
- [ ] **单位、聚合方式、时区**是否确认？时间是否已换算为服务器时区？
- [ ] 是否**纯只读**？——工具/技能标"只读"不等于数据库账号一定无写权限，账号权限由管理员在库侧强制。
- [ ] 结果是否含个人信息、商业敏感数据或过量原始采样？

## 七、禁止事项

本技能默认只为**获批读数**服务：不自行创建/删除数据库、时间序列、权限或数据；不写入、删除或改变数据；不因报错去试别的设备路径、别的 root、默认密码或放宽权限。生产变更必须作为**单独任务**、经明确授权并按管理员流程处理。

## 八、常见坑与修法

- tree 路径里出现 `date_bin` → 改为 `GROUP BY ([start, end), interval)`。
- 一个 select 里混了原始列和聚合 → 拆成两条。
- 跨设备结果难消费 → 加 `ALIGN BY DEVICE`。
- 列太多 → 加路径约束或 `SLIMIT/SOFFSET`。
- 填充结果反常 → 检查 `PREVIOUS/LINEAR/常量` 对该测点是否语义合理。
- 服务器版本不是 V1.3.x → 先确认版本，再给迁移敏感 SQL。
