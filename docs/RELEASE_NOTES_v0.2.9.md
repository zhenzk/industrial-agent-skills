# industrial-agent-skills v0.2.9

CI guard release. No skill content changed; cold-chain rule remains
2–6 °C, iotdashboard stays V1.0 / zhenzk.

## Changes

- `scripts/check_repo.py` now resolves backticked relative paths in
  each `SKILL.md` (e.g. `example/mqtt-demo.js`,
  `references/BUILD_STEPS.md`) against that skill's root. SKILL.md
  is the entry point an agent follows, and neither the
  Markdown-link check nor the `@`-reference check saw these paths,
  so a renamed example would silently break the instructions.
  Negative test (planted broken path) fails as expected; all
  existing paths pass.
- Version bumped to 0.2.9 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 新增 SKILL.md 反引号相对路径守卫
（如 `example/mqtt-demo.js`、`references/BUILD_STEPS.md`，按
skill 根目录解析）。SKILL.md 是 agent 照着走的入口，Markdown
链接检查与 `@` 引用检查都看不见这类路径，示例改名会静默弄断
说明。负向测试（植入坏路径）正确失败，现有路径全部通过。
本版未改 skill 内容，冷链口径仍为 2–6℃，iotdashboard 仍为
V1.0 / 署名 zhenzk。
