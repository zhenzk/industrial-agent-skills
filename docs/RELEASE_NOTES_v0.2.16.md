# industrial-agent-skills v0.2.16

CI guard release. Cold-chain rule remains 2–6 °C, iotdashboard
stays pinned at V1.0 / zhenzk.

## Changes

- `scripts/check_repo.py` now guards the README `npx skills add`
  examples: every `--skill <name>` (EN + ZH) must name a skill
  folder that exists in this repo, and the `<owner>/<repo>` slug
  must match marketplace.json's owner/name, so a renamed skill or
  repo cannot break the copy-paste install for non-Claude-Code
  agents while CI stays green. Negative test (planted wrong skill
  name) fails as expected; the current tree passes.
- Version bumped to 0.2.16 (marketplace.json, plugin.json, README
  verification-status headings EN/ZH).

## 中文说明

CI 守卫版：`check_repo.py` 新增 README `npx skills add` 示例
守卫——中英两处每个 `--skill <name>` 必须指向真实存在的
skill 文件夹，`<owner>/<repo>` 必须与 marketplace.json 的
owner/name 一致，skill 或仓库改名不能在 CI 全绿时悄悄弄坏
非 Claude Code agent 的复制粘贴安装。负向测试（植入错误
skill 名）正确使检查失败，当前仓库通过。冷链口径仍为
2–6℃，iotdashboard 仍为 V1.0 / 署名 zhenzk。版本 bump 到
0.2.16（marketplace.json、plugin.json、README 中英验证状态
标题）。
