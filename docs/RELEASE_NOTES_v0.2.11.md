# industrial-agent-skills v0.2.11

CI guard release. No skill content changed; cold-chain rule remains
2–6 °C, iotdashboard stays V1.0 / zhenzk.

## Changes

- `scripts/check_repo.py` now checks that every skill folder is
  listed in both README skill tables (EN linked row and ZH plain
  row). The CI-coverage guard already catches a new skill missing
  from ci.yml, but nothing caught a new skill missing from the
  README — it would ship invisible to users while CI stayed green.
  Negative test (planted missing row) fails as expected; all five
  current skills pass.
- Version bumped to 0.2.11 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 新增 README 双语 skill 表完整性
守卫——每个 skill 文件夹必须同时出现在英文表（链接行）与
中文表（纯文本行）里。此前 CI 覆盖守卫能抓新增 skill 没接进
ci.yml，但没人抓新增 skill 漏写 README——会发出去却让用户
看不见、CI 仍全绿。负向测试（植入缺行）正确失败，现有五个
skill 全部通过。本版未改 skill 内容，冷链口径仍为 2–6℃，
iotdashboard 仍为 V1.0 / 署名 zhenzk。
