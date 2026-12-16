# industrial-agent-skills v0.2.4

CI guard release. No skill content changed.

## Changes

- `scripts/check_repo.py` now also resolves backticked `@path`
  mentions inside a skill against that skill's root. iotdashboard's
  routing table points at `@references/...`, `@templates/...`,
  `@scripts/...` and `@tests/...` files (41 mentions across the repo);
  the existing Markdown-link check cannot see them, so renaming a
  reference file would have broken the skill's routing silently.
  All 41 currently resolve; a planted broken reference fails the
  check (negative test verified locally).
- Version bumped to 0.2.4 in marketplace.json, plugin.json and the
  README verification-status headings (EN/ZH), guarded by the
  existing version-consistency check.
- Cold-chain rule remains 2-6°C (chilled storage, not frozen);
  iotdashboard stays V1.0 / zhenzk.

## 中文说明

CI 守卫版，未改 skill 内容。`check_repo.py` 新增 skill 内反引号
`@路径` 引用检查：iotdashboard 路由表指向的
`@references/...`、`@templates/...` 等共 41 处引用此前不在
Markdown 链接检查范围内，引用文件改名会静默断路由；现按 skill
根目录解析，41 处全通，植入坏引用的负向测试正确失败。版本
0.2.4（marketplace/plugin/README 中英标题同步）。冷链口径仍为
2–6℃，iotdashboard 定版 V1.0 / 署名 zhenzk 不变。
