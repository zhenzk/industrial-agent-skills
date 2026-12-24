# industrial-agent-skills v0.2.8

CI guard release. No skill content changed; cold-chain rule remains
2–6 °C, iotdashboard stays V1.0 / zhenzk.

## Changes

- `scripts/check_repo.py` now parses every JSON file under the
  skills tree (example payloads, Modbus register maps,
  `package.json` / `package-lock.json`). A trailing comma or other
  syntax slip in an example previously shipped silently and only
  surfaced when a user copied the file; it now fails the repo
  check. Negative test (planted invalid JSON) fails as expected;
  all existing JSON files pass.
- Version bumped to 0.2.8 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 新增示例 JSON 解析守卫——skills
树下每个 JSON（示例载荷、Modbus 寄存器表、package.json /
package-lock.json）必须能解析。示例里多一个尾逗号以前会静默
发出去、等用户复制时才暴露，现在检查直接失败。负向测试
（植入非法 JSON）正确失败，现有 JSON 全部通过。本版未改
skill 内容，冷链口径仍为 2–6℃，iotdashboard 仍为 V1.0 /
署名 zhenzk。
