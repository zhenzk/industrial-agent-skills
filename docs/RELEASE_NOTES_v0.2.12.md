# industrial-agent-skills v0.2.12

CI guard release. No skill content changed; cold-chain rule remains
2–6 °C, iotdashboard stays V1.0 / zhenzk.

## Changes

- `scripts/check_repo.py` now checks that the README
  verification-status lists carry a changelog entry for the
  current version in both languages (EN `- vX.Y.Z:` and ZH
  `- vX.Y.Z：`). The heading guard already caught a half-bumped
  version heading, but a release whose changelog entry was never
  written would still pass CI with the previous version's entry
  on top. Negative test (planted missing entry) fails as
  expected; the current README passes.
- Version bumped to 0.2.12 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 新增 README 双语最新版本条目守卫——
验证状态列表必须有当前版本的英文（`- vX.Y.Z:`）与中文
（`- vX.Y.Z：`）条目。标题守卫只能抓半截 bump，发版漏写条目
时上一版条目顶在最上面、CI 仍全绿。负向测试（植入缺条目）
正确使检查失败，当前 README 通过。本版未改 skill 内容，冷链
口径仍为 2–6℃，iotdashboard 仍为 V1.0 / 署名 zhenzk。版本
bump 到 0.2.12（marketplace.json、plugin.json、README 中英
验证状态标题）。
