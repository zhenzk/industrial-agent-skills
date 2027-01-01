# industrial-agent-skills v0.2.15

CI guard release. Cold-chain rule remains 2–6 °C, iotdashboard
stays pinned at V1.0 / zhenzk.

## Changes

- `scripts/check_repo.py` now guards the README install commands:
  both the EN and ZH sections must contain
  `/plugin install <plugin>@<marketplace>` matching the names in
  plugin.json and marketplace.json, so renaming either manifest
  cannot break the copy-paste install while CI stays green.
  Negative test (planted wrong command) fails as expected; the
  current tree passes.
- Version bumped to 0.2.15 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 新增 README 安装命令守卫——中英两处
都必须是与 plugin.json、marketplace.json 名称一致的
`/plugin install <plugin>@<marketplace>`，任一清单改名不能在
CI 全绿时悄悄弄坏复制粘贴安装。负向测试（植入错误命令）正确使
检查失败，当前仓库通过。冷链口径仍为 2–6℃，iotdashboard 仍为
V1.0 / 署名 zhenzk。版本 bump 到 0.2.15（marketplace.json、
plugin.json、README 中英验证状态标题）。
