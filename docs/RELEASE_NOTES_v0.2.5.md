# industrial-agent-skills v0.2.5

CI guard release. No skill content changed; cold-chain rule remains
2–6 °C, iotdashboard stays V1.0 / zhenzk.

## Changes

- `scripts/check_repo.py` now requires
  `docs/RELEASE_NOTES_v<version>.md` to exist for the current
  plugin version. That file is the auto-release trigger: bumping
  the version in the JSON manifests and README without adding the
  notes file would push green and silently publish nothing.
  Negative test (notes file renamed away) fails the check as
  expected.
- Version bumped to 0.2.5 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 新增发版说明守卫——当前版本的
`docs/RELEASE_NOTES_v<版本>.md` 必须存在。它是自动发版的触发器，
只 bump 版本不写说明会推送成功却静默什么都不发。负向测试（临时
移走说明文件）正确使检查失败。本版未改 skill 内容，冷链口径仍为
2–6℃，iotdashboard 仍为 V1.0 / 署名 zhenzk。
