# Industrial Agent Skills

Agent skills for industrial and IoT coding — written from real factory-floor
experience, so a coding agent stops making the classic mistakes (wrong units,
wrong thresholds, wrong register addresses).

> **Community project, not affiliated with any vendor.** All demo data in this
> repo is synthetic **mock data**, clearly labelled as such. No real production
> data, no client names, no brand names.

## Skills

| Skill | What it teaches the agent |
| --- | --- |
| [mqtt-dashboard](plugins/industrial-agent-skills/skills/mqtt-dashboard/SKILL.md) | MQTT real-time dashboards: broker connection, subscriptions, JSON parsing, reconnection, ECharts live charts, WebSocket push |
| [factory-screen](plugins/industrial-agent-skills/skills/factory-screen/SKILL.md) | 2.5D factory screen scaffolding: isometric layout, realistic (not flat-icon) symbols, valve / conveyor live states |
| [cold-chain-monitor](plugins/industrial-agent-skills/skills/cold-chain-monitor/SKILL.md) | Cold-chain monitoring rules: refrigerated storage is **2–6 °C, not −16 °C**, threshold alarms, trend summaries, data validation |
| [modbus-map](plugins/industrial-agent-skills/skills/modbus-map/SKILL.md) | Modbus register maps: documenting addresses, types, units and scale; reading holding registers; endianness and 0-based vs 1-based traps |

Each skill folder contains a `SKILL.md` (English, standard skill format) and a
runnable `example/` with short verification notes.

## Install in Claude Code

This repo is a plugin marketplace. In Claude Code:

```
/plugin marketplace add zhenzk/industrial-agent-skills
/plugin install industrial-agent-skills@industrial-agent-skills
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
```

Open `plugins/industrial-agent-skills/skills/factory-screen/example/index.html`
in a browser for the 2.5D screen scaffold demo. Build steps (2.5D + the
seven-step Blender/Three.js workflow for a real 3D dashboard) are in
`plugins/industrial-agent-skills/skills/factory-screen/BUILD_STEPS.md`.

## Layout

```
.
├── .claude-plugin/marketplace.json      # marketplace catalog
└── plugins/industrial-agent-skills/
    ├── .claude-plugin/plugin.json       # plugin manifest
    └── skills/<name>/
        ├── SKILL.md                     # skill instructions (English)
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

## 四个 skill

| Skill | 内容 |
| --- | --- |
| mqtt-dashboard | MQTT 实时看板：broker 连接、订阅、JSON 解析、断线重连、ECharts 实时图、WebSocket 推浏览器 |
| factory-screen | 2.5D 制造大屏脚手架：等距布局原则、写实图元（不要扁平图标）、阀门 / 输送线动态状态 |
| cold-chain-monitor | 冷链监控规则：低温冷库是 **2–6℃，不是 −16℃**、阈值告警、趋势总结、数据校验 |
| modbus-map | Modbus 寄存器表：地址、类型、单位、倍率的文档写法，读保持寄存器，大小端与 0 基 / 1 基地址陷阱 |

每个 skill 文件夹里有英文 `SKILL.md`（标准 skill 格式）与可运行的 `example/`。

## 在 Claude Code 里安装

```
/plugin marketplace add zhenzk/industrial-agent-skills
/plugin install industrial-agent-skills@industrial-agent-skills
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
```

用浏览器打开 `plugins/industrial-agent-skills/skills/factory-screen/example/index.html`
看 2.5D 大屏脚手架演示。搭建步骤（2.5D + 七步 Blender/Three.js 做真 3D 大屏）
在 `plugins/industrial-agent-skills/skills/factory-screen/BUILD_STEPS.md`。

## 许可证

MIT © 2026 zhenzk
