# v0.1.0 发布清单

按顺序做。标「你」的步骤需要仓库所有者本人操作（登录、付费账号或对外发布）；标「Claude」的可以让开发助手代做，但对外可见的操作要你先点头。

资料核实日期：2026-12-18。各平台规则会变，提交前再打开链接看一遍。

## A. 合并与打包

| # | 步骤 | 谁 | 怎么做 |
|---|---|---|---|
| A1 | 按顺序合并 PR #1 → #6（每个 PR 都基于上一个分支） | 你 | GitHub 上逐个 Merge；合并 #1 后，#2 的 base 会自动变成 main |
| A2 | 确认 `main` 上测试通过 | Claude | `python -m unittest discover -s tests`；`python evals/check.py evals/runs/2026-12-18` |
| A3 | 把 CHANGELOG 里 `[0.1.0]` 的日期改成实际发布日 | Claude | 一行改动 |
| A4 | 打包 | Claude | `python tools/package_skill.py` → `dist/ezstudy-v0.1.0.zip`（压缩包里是 `ezstudy/SKILL.md`…，固定时间戳，同样输入得到同样文件） |
| A5 | 验证插件清单 | Claude | `claude plugin validate --strict .`（已通过，2026-12-18） |
| A6 | 打 tag 并建 GitHub Release `v0.1.0`，附 `ezstudy-v0.1.0.zip`，正文用 CHANGELOG 的 0.1.0 段 | Claude（你点头后） | `gh api repos/TrezzyCode/Ezstudy/releases -f tag_name=v0.1.0 …`，再上传附件 |

## B. 仓库设置

| # | 步骤 | 谁 | 内容 |
|---|---|---|---|
| B1 | 一句话简介（About） | Claude（你点头后） | `Turn CS lecture slides into visual study materials with page citations: knowledge map, exam priorities, and a study route by time left. Agent Skill for Claude.` |
| B2 | Website | Claude（你点头后） | 先留空；做了 GitHub Pages 样例页后再填 |
| B3 | Topics | Claude（你点头后） | `claude-skills` `agent-skills` `claude-code-plugin` `study-tools` `education` `computer-science` `exam-prep` `knowledge-map` |
| B4 | 打开 Discussions，建分类：Q&A、Show your notes、Ideas | Claude（你点头后） | 仓库设置 API |
| B5 | Social preview | **你** | Settings → General → Social preview → 上传 `docs/brand/social-preview.png`（GitHub 没有开放这个 API） |
| B6 | 新建 4 个 good first issue（草稿在 `good-first-issues.md`），加 `good first issue` 和 `help wanted` 标签 | Claude（你点头后） | `gh api` 建标签和 issue |

## C. 安装方式（README 已写好）

- **Claude Code（插件市场，仓库本身就是一个市场）**：`/plugin install ezstudy --marketplace TrezzyCode/Ezstudy`；或者先 `claude plugin marketplace add TrezzyCode/Ezstudy`，再 `claude plugin install ezstudy@trezzycode-ezstudy`。
- **Claude 网页版 / 桌面版 / Cowork**：从 Release 下载 `ezstudy-v0.1.0.zip` 上传。
- **其他 Agent Skills 工具**：`npx skills add TrezzyCode/Ezstudy`，或复制 `skills/ezstudy/`。

## D. 目录与合集收录

门槛不同，所以分批提交。来源：[awesome-agent-skills-directories](https://github.com/QThans/awesome-agent-skills-directories)（2026-10-29 逐条核实的汇总表），以及 [Claude Code 发布文档](https://code.claude.com/docs/en/plugins/publish.md)。

| 目录 | 怎么提交 | 门槛 | 时间 |
|---|---|---|---|
| GitHub topics | 设置 topics 即可 | 无 | 发布当天（B3） |
| 自己的插件市场 | `.claude-plugin/marketplace.json` 已在仓库里 | 无 | 发布当天 |
| [skills.sh](https://skills.sh) | 不用提交；有人运行 `npx skills add TrezzyCode/Ezstudy` 就会出现 | 无 | 自动 |
| [Anthropic 插件目录](https://claude.ai/directory/manage) | **你**在开发者门户提交，按 [Submit a plugin](https://claude.com/docs/plugins/submit#submit-a-plugin) | 需要付费 claude.ai 账号；仓库要有 `.claude-plugin/plugin.json`（已有，含 1024px 图标）；门户还有 CLI 不查的安全和政策审核 | 第 1 周 |
| [claudemarketplaces.com](https://claudemarketplaces.com/submit) | **你**用 GitHub 登录提交仓库（要求真人提交） | 免费；「合适就收」 | 第 1 周 |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | PR：分支 `add-ezstudy`，加 Skill 文件夹和 README 一行 | 会把 Skill 复制进他们的仓库 | 第 1 周（可选，复制后更新不同步） |
| [BehiSecc/awesome-claude-skills](https://github.com/BehiSecc/awesome-claude-skills) | PR：在合适分类下加一行 | 没写门槛 | 第 1 周 |
| [travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills) | PR：在 Individual Skills 表加一行 | **≥10 星**；多于一个文件；非推广；一个 PR 一项；用 AI 帮忙写的 PR 必须注明 | 满 10 星后 |
| [heilcheng/awesome-agent-skills](https://github.com/heilcheng/awesome-agent-skills) | PR：分类末尾加一行，别的不改；提交前读 `AGENTS.md` | **≥20 星，仓库满 14 天** | 第 3 周起 |
| [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | **你**填网页 issue 表单（不接受 PR，不接受 agent 提交） | 首次提交后满 14 天的持续开发，或 ≥100 星；描述 10–500 字符、不推销、无 emoji | 第 3 周起 |
| [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) | PR：标题 `Add skill: TrezzyCode/ezstudy`，描述 ≤10 个词 | 要求「真实社区使用」，不收全新 Skill | 有真实用户反馈后（第 4 周） |

可直接用的一行描述（≤10 词，英文）：`Turn CS lecture slides into cited, visual study plans.`

## E. 推广

文案草稿见 `posts.md`，节奏见 `calendar.md`。发帖前先读该社区当期规则；只在你本来就活跃或规则允许自我推广的地方发；不拉票、不刷赞。

## F. 发布后

- 每周看 issue 和 Discussions，48 小时内回复。
- 学生试用（2–3 人）记录到 CHANGELOG 的 Student trial 段（只写课程和年级，不写名字）。
- 有 ≥10 星后提交 travisvn；≥20 星且满 14 天后提交 heilcheng 和 hesreallyhim。
