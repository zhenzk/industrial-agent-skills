# industrial-agent-skills v0.2.10

CI guard release. No skill content changed; cold-chain rule remains
2–6 °C, iotdashboard stays V1.0 / zhenzk.

## Changes

- `scripts/check_repo.py` now resolves each marketplace plugin
  entry's `source` path to a directory containing
  `.claude-plugin/plugin.json` whose `name` matches the entry.
  Version consistency was already checked, but a typo'd `source`
  would make the plugin uninstallable while CI stayed green.
  Negative test (planted typo path) fails as expected; the real
  entry passes.
- Version bumped to 0.2.10 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 新增 marketplace source 守卫——每个
插件条目的 `source` 必须指向含 `.claude-plugin/plugin.json`
且名称与条目一致的目录。此前只查版本一致，source 路径打错会
让插件装不上而 CI 仍全绿。负向测试（植入错路径）正确失败，
真实条目通过。本版未改 skill 内容，冷链口径仍为 2–6℃，
iotdashboard 仍为 V1.0 / 署名 zhenzk。
