# industrial-agent-skills v0.2.7

CI guard release. No skill content changed; cold-chain rule remains
2–6 °C, iotdashboard stays V1.0 / zhenzk.

## Changes

- The `scripts/check_repo.py` CI-coverage guard (v0.2.6) now also
  covers Python files: every `.py` under the skills tree, plus
  `scripts/` itself, must be named in ci.yml or covered by a
  `<dir>/*.py` glob there (iotdashboard's `py_compile` step uses
  directory globs). A new Python example or helper that nobody
  wired into CI now fails the check instead of shipping without
  even a syntax check while CI stays green. Negative test (an
  unwired `.py` planted under a skill) fails as expected; the
  existing glob-covered iotdashboard files pass.
- Version bumped to 0.2.7 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 的 CI 覆盖守卫（v0.2.6）扩展到
Python 文件——skills 树下每个 `.py` 及 `scripts/` 本身必须出现
在 ci.yml 里，或被其中的 `<目录>/*.py` glob 覆盖（iotdashboard
的 py_compile 步骤用的就是目录 glob）。新增 Python 示例/工具
没人接线现在会在检查时失败，不再连语法检查都没过、CI 全绿就
发出去。负向测试（在 skill 下植入未接线 .py）正确失败，已有
glob 覆盖的 iotdashboard 文件正常通过。本版未改 skill 内容，
冷链口径仍为 2–6℃，iotdashboard 仍为 V1.0 / 署名 zhenzk。
