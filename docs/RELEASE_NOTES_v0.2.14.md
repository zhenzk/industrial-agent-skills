# industrial-agent-skills v0.2.14

CI guard release. Cold-chain rule remains 2–6 °C, iotdashboard
stays pinned at V1.0 / zhenzk.

## Changes

- `scripts/check_repo.py` now guards license consistency:
  plugin.json's `license` field must match the root LICENSE
  file's title line (e.g. "MIT" vs "MIT License"), so the
  marketplace manifest and the license file cannot drift apart
  while CI stays green. Negative test (planted mismatch) fails
  as expected; the current tree passes.
- Version bumped to 0.2.14 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 新增 license 一致性守卫——
plugin.json 的 `license` 字段必须与根目录 LICENSE 标题行一致
（如 "MIT" 对 "MIT License"），市场清单与许可证文件不能在
CI 全绿时悄悄不一致。负向测试（植入不一致）正确使检查失败，
当前仓库通过。冷链口径仍为 2–6℃，iotdashboard 仍为
V1.0 / 署名 zhenzk。版本 bump 到 0.2.14（marketplace.json、
plugin.json、README 中英验证状态标题）。
