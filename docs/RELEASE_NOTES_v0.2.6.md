# industrial-agent-skills v0.2.6

CI guard release. No skill content changed; cold-chain rule remains
2–6 °C, iotdashboard stays V1.0 / zhenzk.

## Changes

- `scripts/check_repo.py` now guards CI coverage: every skill folder
  must be named in ci.yml's skills-ref validation loop, and every
  example .js file under the skills tree must be wired into ci.yml.
  Those CI steps hardcode paths, so a new skill or example that
  nobody wired in would have shipped unvalidated while CI stayed
  green. Negative tests (a skill dropped from the loop, an unwired
  JS file planted) fail the check as expected.
- Version bumped to 0.2.6 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 新增 CI 覆盖守卫——每个 skill 文件夹必须
出现在 ci.yml 的 skills-ref 校验循环里，每个示例 .js 必须接进
ci.yml。这些步骤是硬编码路径的，新增 skill 或示例没人接线就会在
CI 全绿的情况下未经校验发出去。负向测试（循环里去掉一个 skill、
植入未接线 JS）正确使检查失败。本版未改 skill 内容，冷链口径仍为
2–6℃，iotdashboard 仍为 V1.0 / 署名 zhenzk。
