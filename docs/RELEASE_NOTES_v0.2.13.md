# industrial-agent-skills v0.2.13

CI guard release. Cold-chain rule remains 2–6 °C, iotdashboard
stays pinned at V1.0 / zhenzk.

## Changes

- `scripts/check_repo.py` now guards the iotdashboard skill's
  pinned attribution: its SKILL.md must keep the
  "定版 V1.0 / 署名 zhenzk" line (now stated explicitly at the top
  of the skill), so a version bump or re-attribution cannot slip
  in while CI stays green. Negative test (planted removal) fails
  as expected; the current tree passes.
- Version bumped to 0.2.13 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 新增 iotdashboard 定版署名守卫——
其 SKILL.md 必须保留「定版 V1.0 / 署名 zhenzk」一行（已在
skill 开头明示），升版或改署名不能在 CI 全绿时悄悄混入。
负向测试（植入删除）正确使检查失败，当前仓库通过。冷链口径
仍为 2–6℃。版本 bump 到 0.2.13（marketplace.json、
plugin.json、README 中英验证状态标题）。
