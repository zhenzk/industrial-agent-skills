# Industrial Agent Skills

Agent skills for industrial and IoT coding — written from real factory-floor
experience, so a coding agent stops making the classic mistakes (wrong units,
wrong thresholds, wrong register addresses).

> **Community project, not affiliated with any vendor.** All demo data in this
> repo is synthetic **mock data**, clearly labelled as such. No real production
> data, no client names, no brand names.

**Live demo:** the factory-screen 2.5D dashboard runs in your browser at
<https://zhenzk.github.io/industrial-agent-skills/> (mock data, single HTML
file, no build step).

These skills target **real telemetry monitoring** — screens fed by live
MQTT / Modbus / OPC UA data with ISA-101 layout and ISA-18.2 alarm
discipline — not 3D simulation or digital-twin demos. If you want a
simulated factory to play with, other tools do that well; this pack is
for the screen an operator actually watches.

![factory-screen demo — ISA-18.2 alarm banner and shelving countdown](plugins/industrial-agent-skills/skills/factory-screen/example/screenshot.png)

## Skills

| Skill | What it teaches the agent |
| --- | --- |
| [mqtt-dashboard](plugins/industrial-agent-skills/skills/mqtt-dashboard/SKILL.md) | MQTT real-time dashboards: broker connection, subscriptions, JSON parsing, reconnection, ECharts live charts, WebSocket push |
| [factory-screen](plugins/industrial-agent-skills/skills/factory-screen/SKILL.md) | 2.5D factory screen scaffolding: isometric layout, realistic (not flat-icon) symbols, valve / conveyor live states, high-performance (ISA-101) mode, ISA-18.2 alarm banner / priorities, alarm-vs-event discipline, analog bars, device detail cards, mock data bus, AI screen editing via dry-run diff (MCP workflow spec) |
| [cold-chain-monitor](plugins/industrial-agent-skills/skills/cold-chain-monitor/SKILL.md) | Cold-chain monitoring rules: refrigerated storage is **2–6 °C, not −16 °C**, persistence + deadband alarm discipline (spike = event, not alarm), trend summaries, data validation |
| [modbus-map](plugins/industrial-agent-skills/skills/modbus-map/SKILL.md) | Modbus register maps: documenting addresses, types, units and scale; reading holding registers; endianness and 0-based vs 1-based traps |
| [iotdashboard](plugins/industrial-agent-skills/skills/iotdashboard/SKILL.md) | Time-series dashboards for non-developers: eight TSDBs (IoTDB, InfluxDB, TDengine, TimescaleDB, QuestDB, ClickHouse, VictoriaMetrics, GreptimeDB) + ThingsBoard + WebSocket push, bounded read-only queries, connection planning, mock prototypes, layout reference images, least-privilege safety rules |

Each skill folder contains a `SKILL.md` (English, standard skill format) and a
runnable `example/` with short verification notes.

## Install

Two channels, pick by agent:

**Claude Code** — this repo is a plugin marketplace:

```
/plugin marketplace add zhenzk/industrial-agent-skills
/plugin install industrial-agent-skills@industrial-agent-skills
```

**Codex, Cursor, Gemini CLI and other SKILL.md agents** — use the
[`skills` CLI](https://github.com/vercel-labs/skills) (no clone needed):

```bash
# List the five skills in this repo
npx skills add zhenzk/industrial-agent-skills --list

# Install one skill (add --global for user-level, --agent <name> to target an agent)
npx skills add zhenzk/industrial-agent-skills --skill factory-screen
```

Or copy a single skill folder into your project's skills directory and use it
directly — each `SKILL.md` is self-contained.

## Try an example

```bash
# MQTT demo (mock mode, no broker needed)
node plugins/industrial-agent-skills/skills/mqtt-dashboard/example/mqtt-demo.js

# Cold-chain threshold check (mock data)
node plugins/industrial-agent-skills/skills/cold-chain-monitor/example/cold-chain-check.js

# Modbus register map validation
node plugins/industrial-agent-skills/skills/modbus-map/example/validate-registers.js

# iotdashboard mock self-test (four TSDB dialects, no real database)
python3 plugins/industrial-agent-skills/skills/iotdashboard/tests/run_mock_tests.py
```

Open `plugins/industrial-agent-skills/skills/factory-screen/example/index.html`
in a browser for the 2.5D screen scaffold demo. Build steps (2.5D + the
seven-step Blender/Three.js workflow for a real 3D dashboard) are in
`plugins/industrial-agent-skills/skills/factory-screen/references/BUILD_STEPS.md`.

## Tests and CI

Every push runs `.github/workflows/ci.yml`: syntax checks, the
factory-screen headless DOM test (`example/test-dom.js`, 63 assertions),
the three JS examples in mock mode, and SKILL.md frontmatter validation.

Whether the skills actually change agent behaviour is measured by hand,
not by CI — see [TESTING.md](TESTING.md) for the with-skill vs without-skill
comparison plan (three scenarios, fixed checklists).

## Verification status

Honest limits, current as of v0.2.16:

- The 2.5D demo is published as a live demo (GitHub Pages) and its
  rendering was checked from a real headless Chromium render: sticky alarm
  banner, alarm rows with the shelving countdown, and a 375 px narrow
  viewport (horizontal overflow found and fixed in v0.1.7). The screenshot
  above is that render. It was not checked in a human's desktop browser.
- The Claude Code marketplace listing was not run through
  `claude plugin validate` on a real Claude Code install (no Claude Code
  CLI on the verification machine). All five skills do pass the reference
  validator (`skills-ref validate`) — also wired into CI.
- The MQTT live-broker path was not verified here (egress proxy blocks raw
  TCP to test.mosquitto.org); mock mode is verified.
- The 3D seven-step workflow is a written method, not exercised end to end
  on this machine (no Blender installed here).
- The MCP dry-run workflow (v0.1.8) is a written spec mapped onto REST
  endpoints; it was not exercised against a live MCP client here.
- The `npx skills add` channel (v0.1.9) was exercised end to end on
  2026-12-12: `--list` discovers the skills in this repo, and installing
  `factory-screen` copied the whole skill folder (SKILL.md, references/,
  example/) into a test project; v0.2.0 added the fifth skill
  (iotdashboard). Other target agents (Codex, Cursor, …) were not
  individually exercised here.
- v0.2.16: `check_repo.py` now also guards the `npx skills add`
  examples — every `--skill <name>` in the README (EN + ZH) must
  name a skill folder that exists, and the `<owner>/<repo>` slug
  must match marketplace.json, so a renamed skill or repo cannot
  break the copy-paste install for non-Claude-Code agents while
  CI stays green. Negative test (planted wrong skill name) fails
  as expected. No skill content changed; cold-chain rule remains
  2-6 C, iotdashboard stays V1.0 / zhenzk.
- v0.2.15: `check_repo.py` now also guards the README install
  commands — both EN and ZH must read
  `/plugin install <plugin>@<marketplace>` matching plugin.json
  and marketplace.json names, so a rename cannot break the
  copy-paste install while CI stays green. Negative test
  (planted wrong command) fails as expected. No skill content
  changed; cold-chain rule remains 2-6 C, iotdashboard stays
  V1.0 / zhenzk.
- v0.2.14: `check_repo.py` now also guards license consistency —
  plugin.json's `license` field must match the root LICENSE
  title line, so the marketplace manifest and the license file
  cannot drift apart while CI stays green. Negative test
  (planted mismatch) fails as expected. No skill content
  changed; cold-chain rule remains 2-6 C, iotdashboard stays
  V1.0 / zhenzk.
- v0.2.13: `check_repo.py` now also guards the iotdashboard
  skill's pinned attribution — its SKILL.md must keep the
  "定版 V1.0 / 署名 zhenzk" line, so a version bump or
  re-attribution cannot slip in while CI stays green. Negative
  test (planted removal) fails as expected. Skill content
  otherwise unchanged; cold-chain rule remains 2-6 C.
- v0.2.12: `check_repo.py` now also checks that the README
  verification-status lists carry a changelog entry for the
  current version in both languages — the heading guard caught a
  half-bumped heading, but a release whose entry was never written
  would still pass with the previous version's entry on top.
  Negative test (planted missing entry) fails as expected. No
  skill content changed; cold-chain rule remains 2-6 C,
  iotdashboard stays V1.0 / zhenzk.
- v0.2.11: `check_repo.py` now also checks that every skill folder
  is listed in both README skill tables (EN linked row and ZH plain
  row) — a new skill nobody added to the README would be invisible
  to users while CI stayed green. Negative test (planted missing
  row) fails as expected. No skill content changed; cold-chain
  rule remains 2-6 C, iotdashboard stays V1.0 / zhenzk.
- v0.2.10: `check_repo.py` now also resolves each marketplace
  plugin entry's `source` to a directory whose plugin.json name
  matches the entry — a typo'd source path would make the plugin
  uninstallable while CI stayed green. Negative test (planted
  typo) fails as expected. No skill content changed; cold-chain
  rule remains 2-6 C, iotdashboard stays V1.0 / zhenzk.
- v0.2.9: `check_repo.py` now also resolves backticked relative
  paths in each SKILL.md (`example/...`, `references/...`) against
  that skill's root — neither the Markdown-link check nor the
  @-reference check saw them, so a renamed example would silently
  break the instructions an agent follows. Negative test (planted
  broken path) fails as expected. No skill content changed;
  cold-chain rule remains 2-6 C, iotdashboard stays V1.0 / zhenzk.
- v0.2.8: `check_repo.py` now also parses every JSON file under the
  skills tree (example payloads, register maps, package.json), so a
  trailing comma in an example fails CI instead of surfacing when a
  user copies it. Negative test (planted invalid JSON) fails as
  expected. No skill content changed; cold-chain rule remains
  2-6 C, iotdashboard stays V1.0 / zhenzk.
- v0.2.7: the `check_repo.py` CI-coverage guard now also covers
  Python files — every .py under the skills tree (plus `scripts/`
  itself) must be named in ci.yml or covered by a `<dir>/*.py` glob
  there (iotdashboard's py_compile step), so a new Python example
  nobody wired in fails CI instead of shipping without even a syntax
  check. Negative test (unwired .py planted) fails as expected. No
  skill content changed; cold-chain rule remains 2-6 C, iotdashboard
  stays V1.0 / zhenzk.
- v0.2.6: `check_repo.py` now also guards CI coverage — every skill
  folder must be named in ci.yml's skills-ref validation loop and
  every example .js file must be wired into ci.yml, since those steps
  hardcode paths and a new skill or example nobody wired in would
  ship unvalidated. Negative tests (skill dropped from the loop,
  unwired JS file) fail CI as expected. No skill content changed;
  cold-chain rule remains 2-6 C, iotdashboard stays V1.0 / zhenzk.
- v0.2.5: `check_repo.py` now also requires
  `docs/RELEASE_NOTES_v<version>.md` for the current version — that
  file is the auto-release trigger, so bumping the version without
  it would silently publish nothing. Negative test (notes file
  renamed away) fails CI as expected. No skill content changed;
  cold-chain rule remains 2-6 C, iotdashboard stays V1.0 / zhenzk.
- v0.2.4: `check_repo.py` now also resolves backticked `@path`
  mentions inside a skill (iotdashboard's `@references/...` /
  `@templates/...` routing table) against the skill root — 41 such
  references, previously invisible to the Markdown-link check, so a
  renamed reference file would have broken routing silently. Negative
  test (planted broken reference) fails CI as expected. No skill
  content changed; cold-chain rule remains 2-6 C.
- v0.2.3: the `check_repo.py` version guard now also covers the README
  verification-status headings (EN "current as of" and ZH "截至" must
  name the plugin version), so a release that bumps the JSON manifests
  but forgets the README fails CI. No skill content changed.
- v0.2.2: `scripts/check_repo.py` (CI) now also guards version
  consistency (marketplace.json vs plugin.json) and the cold-chain
  defaults (SKILL.md states 2-6 C; example LOW=2 / HIGH=6), so a frozen
  range or a half-bumped version fails CI instead of shipping quietly.
  No skill content changed in this release.
- v0.2.1: the cold-chain example now implements the persistence /
  deadband / warning-band / event-vs-alarm discipline its SKILL.md always
  described, with 12 headless assertions (`example/test-cold-chain.js`,
  wired into CI). The demo HTML did not change in this release, so its
  rendering was not re-checked; please open the live demo and look.

## Layout

```
.
├── .claude-plugin/marketplace.json      # marketplace catalog
├── .github/workflows/ci.yml            # CI: syntax, DOM test, examples, frontmatter
├── scripts/check_repo.py               # repo checks used by CI
├── TESTING.md                          # skill A/B test plan (with vs without skill)
└── plugins/industrial-agent-skills/
    ├── .claude-plugin/plugin.json       # plugin manifest
    └── skills/<name>/
        ├── SKILL.md                     # skill instructions (English)
        ├── references/                  # long reference docs (loaded on demand)
        └── example/                     # runnable demo + notes
```

## Contributing

PRs welcome — especially new skills grounded in real industrial work, and
corrections to thresholds, units or protocol details. Keep examples runnable
and demo data labelled as mock.

## License

MIT © 2026 zhenzk

---

# 工业 Agent Skill 包（中文）

面向工业与物联网开发的 agent skill 集合，来自真实的工厂项目经验，帮编码助手避开
那些经典低级错误：单位错、阈值错、寄存器地址错。

> **社区非官方项目，与任何厂商无关。** 仓库里的演示数据全部是明确标注的
> **mock（模拟）数据**，不含真实生产数据、客户名称与品牌。

**在线演示：** factory-screen 2.5D 大屏可直接在浏览器打开
<https://zhenzk.github.io/industrial-agent-skills/>（mock 数据，单 HTML
文件，零构建）。

这套 skill 面向**真实遥测监控**——接 MQTT / Modbus / OPC UA 实时数据、
按 ISA-101 布局与 ISA-18.2 告警纪律做的操作员大屏——不是 3D 仿真或
数字孪生演示。想要可玩的仿真工厂，别的工具做得很好；这个包做的是
操作员真正盯着看的那块屏。

![factory-screen 演示：ISA-18.2 告警横幅与搁置倒计时](plugins/industrial-agent-skills/skills/factory-screen/example/screenshot.png)

## 五个 skill

| Skill | 内容 |
| --- | --- |
| mqtt-dashboard | MQTT 实时看板：broker 连接、订阅、JSON 解析、断线重连、ECharts 实时图、WebSocket 推浏览器 |
| factory-screen | 2.5D 制造大屏脚手架：等距布局原则、写实图元（不要扁平图标）、阀门 / 输送线动态状态、高性能模式（ISA-101）、ISA-18.2 告警横幅与优先级、告警与事件之分、模拟量条、设备详情卡、mock 数据总线、AI 改屏走 dry-run diff（MCP 工作流规格） |
| cold-chain-monitor | 冷链监控规则：低温冷库是 **2–6℃，不是 −16℃**、持久化+死区告警纪律（尖峰记事件不告警）、趋势总结、数据校验 |
| modbus-map | Modbus 寄存器表：地址、类型、单位、倍率的文档写法，读保持寄存器，大小端与 0 基 / 1 基地址陷阱 |
| iotdashboard | 时序数据看板助手：面向零基础用户，八种时序库（IoTDB / InfluxDB / TDengine / TimescaleDB / QuestDB / ClickHouse / VictoriaMetrics / GreptimeDB）+ ThingsBoard + WebSocket 实时推送，有界只读查询、接入规划、模拟原型、版式参考图、只读最小权限安全底线 |

每个 skill 文件夹里有英文 `SKILL.md`（标准 skill 格式）与可运行的 `example/`。

## 安装

两种通道，按你用的 agent 选：

**Claude Code**——本仓就是插件市场：

```
/plugin marketplace add zhenzk/industrial-agent-skills
/plugin install industrial-agent-skills@industrial-agent-skills
```

**Codex、Cursor、Gemini CLI 等支持 SKILL.md 的 agent**——用
[`skills` CLI](https://github.com/vercel-labs/skills)，不用 clone：

```bash
# 先看本仓的五个 skill
npx skills add zhenzk/industrial-agent-skills --list

# 装单个 skill（--global 装到用户级，--agent <名字> 指定 agent）
npx skills add zhenzk/industrial-agent-skills --skill factory-screen
```

也可以只把单个 skill 文件夹拷到项目里直接用。

## 快速试一试

```bash
# MQTT 演示（mock 模式，不需要 broker）
node plugins/industrial-agent-skills/skills/mqtt-dashboard/example/mqtt-demo.js

# 冷链阈值检查（mock 数据）
node plugins/industrial-agent-skills/skills/cold-chain-monitor/example/cold-chain-check.js

# Modbus 寄存器表校验
node plugins/industrial-agent-skills/skills/modbus-map/example/validate-registers.js

# iotdashboard mock 自测（四库方言，不连真库）
python3 plugins/industrial-agent-skills/skills/iotdashboard/tests/run_mock_tests.py
```

用浏览器打开 `plugins/industrial-agent-skills/skills/factory-screen/example/index.html`
看 2.5D 大屏脚手架演示。搭建步骤（2.5D + 七步 Blender/Three.js 做真 3D 大屏）
在 `plugins/industrial-agent-skills/skills/factory-screen/references/BUILD_STEPS.md`。

## 测试与 CI

每次推送都会跑 `.github/workflows/ci.yml`：语法检查、2.5D 演示的无头
DOM 测试（`example/test-dom.js`，63 项断言）、三个 JS 示例的 mock 模式、
SKILL.md frontmatter 校验。

skill 是否真的改变了 agent 的产出，CI 测不出来，要手工对照测——见
[TESTING.md](TESTING.md)（有 skill 与无 skill 的对照计划，三个场景，
固定检查清单）。

## 验证状态（截至 v0.2.16，如实记录）

- 2.5D 演示已上线 GitHub Pages 在线演示，渲染用真实无头 Chromium
  截图核对过：吸顶告警横幅、带搁置倒计时的告警行、375 px 窄屏
  （v0.1.7 发现横向溢出并已修复）。上方截图即该次渲染；未在真人
  桌面浏览器里看过。
- Claude Code 插件市场未在真实 Claude Code 上跑过
  `claude plugin validate`（验证机上没有 Claude Code CLI）；但五个
  skill 都通过了参考校验器（`skills-ref validate`），CI 里也接了这一步。
- MQTT 真实 broker 未验证（本机出口代理挡住了到 test.mosquitto.org
  的 TCP）；mock 模式已验证。
- 3D 七步法只是写成文档的方法，未在本机端到端实操（本机无 Blender）。
- MCP dry-run 工作流（v0.1.8）是映射到 REST 接口的书面规格，未在本机
  对真实 MCP 客户端实测。
- `npx skills add` 通道（v0.1.9）已于 2026-12-12 端到端实测：
  `--list` 能发现本仓的 skill，装 `factory-screen` 时整文件夹
  （SKILL.md、references/、example/）完整复制进了测试项目；v0.2.0
  新增第五个 skill（iotdashboard）。Codex、Cursor 等其他目标 agent
  未逐个实测。
- v0.2.16：`check_repo.py` 新增 `npx skills add` 示例守卫——
  README 中英两处每个 `--skill <name>` 必须指向真实存在的
  skill 文件夹，`<owner>/<repo>` 必须与 marketplace.json
  一致，skill 或仓库改名不能在 CI 全绿时悄悄弄坏非
  Claude Code agent 的复制粘贴安装。负向测试（植入错误
  skill 名）正确使检查失败。本版未改 skill 内容，冷链口径
  仍为 2–6℃，iotdashboard 仍为 V1.0 / 署名 zhenzk。
- v0.2.15：`check_repo.py` 新增 README 安装命令守卫——中英
  两处都必须是与 plugin.json、marketplace.json 名称一致的
  `/plugin install <plugin>@<marketplace>`，改名不能在 CI
  全绿时悄悄弄坏复制粘贴安装。负向测试（植入错误命令）正确
  使检查失败。本版未改 skill 内容，冷链口径仍为 2–6℃，
  iotdashboard 仍为 V1.0 / 署名 zhenzk。
- v0.2.14：`check_repo.py` 新增 license 一致性守卫——
  plugin.json 的 `license` 字段必须与根目录 LICENSE 标题行
  一致，市场清单与许可证文件不能在 CI 全绿时悄悄不一致。
  负向测试（植入不一致）正确使检查失败。本版未改 skill
  内容，冷链口径仍为 2–6℃，iotdashboard 仍为 V1.0 / 署名
  zhenzk。
- v0.2.13：`check_repo.py` 新增 iotdashboard 定版署名守卫——
  其 SKILL.md 必须保留「定版 V1.0 / 署名 zhenzk」一行，升版或
  改署名不能在 CI 全绿时悄悄混入。负向测试（植入删除）正确使
  检查失败。除明示定版口径外未改 skill 内容，冷链口径仍为
  2–6℃。
- v0.2.12：`check_repo.py` 新增 README 双语最新版本条目守卫——
  验证状态列表必须有当前版本的英文与中文条目；标题守卫只能抓
  半截 bump，发版漏写条目时上一版条目顶在最上面仍会全绿。
  负向测试（植入缺条目）正确使检查失败。本版未改 skill 内容，
  冷链口径仍为 2–6℃，iotdashboard 仍为 V1.0 / 署名 zhenzk。
- v0.2.11：`check_repo.py` 新增 README 双语 skill 表完整性守卫——
  每个 skill 文件夹必须同时出现在英文表（链接行）与中文表
  （纯文本行）里，新增 skill 漏写 README 会让用户看不见而 CI
  仍全绿。负向测试（植入缺行）正确使检查失败。本版未改 skill
  内容，冷链口径仍为 2–6℃，iotdashboard 仍为 V1.0 / 署名
  zhenzk。
- v0.2.10：`check_repo.py` 新增 marketplace source 守卫——每个
  插件条目的 `source` 必须指向含 plugin.json 且名称一致的目录，
  路径打错会让插件装不上而 CI 仍全绿。负向测试（植入错路径）
  正确使检查失败。本版未改 skill 内容，冷链口径仍为 2–6℃，
  iotdashboard 仍为 V1.0 / 署名 zhenzk。
- v0.2.9：`check_repo.py` 新增 SKILL.md 反引号相对路径守卫
  （`example/...`、`references/...` 按 skill 根目录解析）——
  Markdown 链接检查与 @ 引用检查都看不见这类路径，示例改名会
  静默弄断 agent 照着走的说明。负向测试（植入坏路径）正确使
  检查失败。本版未改 skill 内容，冷链口径仍为 2–6℃，
  iotdashboard 仍为 V1.0 / 署名 zhenzk。
- v0.2.8：`check_repo.py` 新增示例 JSON 解析守卫——skills 树下
  每个 JSON（示例载荷、寄存器表、package.json）必须能解析，
  示例里多一个尾逗号会在 CI 失败，不再等用户复制时才暴露。
  负向测试（植入非法 JSON）正确使检查失败。本版未改 skill
  内容，冷链口径仍为 2–6℃，iotdashboard 仍为 V1.0 / 署名
  zhenzk。
- v0.2.7：`check_repo.py` 的 CI 覆盖守卫扩展到 Python 文件——
  skills 树下每个 .py（及 `scripts/` 本身）必须出现在 ci.yml 里，
  或被其中的 `<目录>/*.py` glob 覆盖（iotdashboard 的 py_compile
  步骤）；新增 Python 示例没人接线会在 CI 失败，不再连语法检查都
  没过就发出去。负向测试（植入未接线 .py）正确使检查失败。本版
  未改 skill 内容，冷链口径仍为 2–6℃，iotdashboard 仍为 V1.0 /
  署名 zhenzk。
- v0.2.6：`check_repo.py` 新增 CI 覆盖守卫——每个 skill 文件夹必须
  出现在 ci.yml 的 skills-ref 校验循环里、每个示例 .js 必须接进
  ci.yml；这些步骤是硬编码路径的，新增 skill 或示例没人接线就会
  未经校验直接发出去。负向测试（循环里去掉一个 skill、放一个未
  接线的 JS）正确使 CI 失败。本版未改 skill 内容，冷链口径仍为
  2–6℃，iotdashboard 仍为 V1.0 / 署名 zhenzk。
- v0.2.5：`check_repo.py` 新增发版说明守卫——当前版本的
  `docs/RELEASE_NOTES_v<版本>.md` 必须存在，它是自动发版的触发器，
  只 bump 版本不写说明会静默什么都不发；负向测试（临时移走说明
  文件）正确使 CI 失败。本版未改 skill 内容，冷链口径仍为 2–6℃，
  iotdashboard 仍为 V1.0 / 署名 zhenzk。
- v0.2.4：`check_repo.py` 新增 skill 内反引号 `@路径` 引用检查
  （iotdashboard 的 `@references/...` / `@templates/...` 路由表共 41 处，
  此前 Markdown 链接检查看不见它们，引用文件改名会静默断路由），
  按 skill 根目录解析；植入坏引用的负向测试正确使 CI 失败。
  本版未改 skill 内容，冷链口径仍为 2–6℃。
- v0.2.3：`check_repo.py` 版本守卫扩展到 README 验证状态标题（英文
  "current as of" 与中文"截至"必须与 plugin 版本一致），只改 JSON
  忘改 README 的半截发版会在 CI 失败。本版未改 skill 内容。
- v0.2.2：`scripts/check_repo.py`（CI）新增版本一致性守卫
  （marketplace.json 与 plugin.json 必须一致）与冷链守卫（SKILL.md
  写明冷藏 2–6℃、示例默认 LOW=2 / HIGH=6），冷冻区间或只改一半的
  版本号会在 CI 失败，不再悄悄发出去。本版未改 skill 内容。
- v0.2.1：冷链示例真正实现了其 SKILL.md 一直写的持久化/死区/预警带/
  告警与事件之分，带 12 项无头断言（`example/test-cold-chain.js`，
  已接 CI）。本版演示 HTML 未改，渲染未复查，请打开在线演示看效果。

## 许可证

MIT © 2026 zhenzk
