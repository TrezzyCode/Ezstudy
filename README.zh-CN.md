<p align="center"><img src="docs/brand/logo-wordmark.png" alt="EzStudy" width="260"></p>

<p align="center">
<b>丢进老师的 slide，按你剩下的时间选路线，得到知识地图、考点优先级和可视化的学习材料。</b><br>
<a href="README.md">English</a> · 简体中文
</p>

<p align="center">
<a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-0b6bcb"></a>
<img alt="Agent Skill" src="https://img.shields.io/badge/Agent%20Skill-ezstudy-b54708">
<img alt="只用 Python 标准库" src="https://img.shields.io/badge/python-stdlib%20only-615d59">
<a href="evals/REPORT.md"><img alt="评测 9/9" src="https://img.shields.io/badge/evals-9%2F9-0b6bcb"></a>
</p>

<p align="center"><img src="docs/images/demo.gif" alt="放入课件、选择路线，得到知识地图、算法步骤和一页速记表" width="800"></p>

## 为什么需要它

计算机课的课件动辄几十页，考试往往比计划来得早。让 AI「总结一下笔记」，页码丢了，考点靠猜，而且不管你还有三周还是三小时，给的都是同一大段文字。EzStudy 是给 IT / CS 学生用的 [Agent Skill](https://agentskills.io/)：逐页读课件，分清「材料明确说会考的」和「推断可能考的」，再按你实际剩下的时间做出可视化的学习材料。

## 三种路线

| 路线 | 什么时候用 | 你会得到 |
|---|---|---|
| **临考极速** | 几小时或几天后考试 | 只排高优先级、带休息的时间块、限时模拟、一页 A4 速记表 |
| **快速上手** | 马上要用（做项目、实习） | 通往目标的最短路径、术语表、能跑的最小例子 |
| **长期学习** | 离考试还有几周 | 按课程顺序分周、间隔复习日、一次展开一周 |

EzStudy 根据剩余时间和目标推荐路线并说明原因，你说换就换。

## 快速开始

**Claude（网页版、桌面版）和 Cowork**
1. 从 [Releases](https://github.com/TrezzyCode/Ezstudy/releases) 下载 `ezstudy-v0.1.0.zip`（或者自己把 `skills/ezstudy` 文件夹压缩成 zip）。
2. 在 Claude 里打开 **Plugins**（[claude.ai/plugins](https://claude.ai/plugins)）→ **Add** → **Upload plugin**，选择这个 zip。需要在 Settings → Capabilities 里打开代码执行。
3. 新开对话，附上课件，说一句什么时候考试。

**Claude Code**（本仓库就是一个插件市场）

```bash
/plugin install ezstudy --marketplace TrezzyCode/Ezstudy
# 或者在终端里：
claude plugin marketplace add TrezzyCode/Ezstudy
claude plugin install ezstudy@trezzycode-ezstudy
```

**其他支持 [Agent Skills](https://agentskills.io/) 格式的工具**：`npx skills add TrezzyCode/Ezstudy`，或者把 `skills/ezstudy/` 复制到该工具读取 Skill 的目录。脚本只需要 Python 3.9 及以上。

## 可以这样说

- 「这是老师的 slide，明早考试，今晚有 4 小时。」（临考）
- 「3 天后考试，这是课件和去年的期末题，帮我看看重点。」（临考，分天，往年题重排）
- 「下周要用 socket 写个小程序，这章笔记里我需要搞懂哪些？」（快速上手）
- 「操作系统期末在 4 周后，每天 1 小时，想把调度真正学懂。」（长期）
- 「按我们课件的做法，演示一次 5 3 8 4 2 的快排划分。」（单个可视化）

## 输出样例

| | |
|---|---|
| ![知识地图](examples/os-scheduling/screenshots/knowledge-map.png) | ![算法步骤](examples/dsa-cram/screenshots/algo-steps.png) |
| **知识地图**：主题框包含知识点，箭头表示「先学」，橙色是高优先级 | **算法步骤**：实际运行算法生成，用你课程的约定 |
| ![速记表](examples/dsa-cram/screenshots/cheatsheet.png) | ![对比表](examples/net-quickstart/screenshots/compare.png) |
| **一页速记表**：每一条都标了页码 | **对比总表**：橙色行是最常考的区别 |
| ![TCP 时序图](examples/net-quickstart/screenshots/tcp-lifecycle.png) | ![长期计划](examples/os-scheduling/screenshots/long-plan-gantt.png) |
| **流程 / 时序图**（Mermaid） | **学习计划**与间隔复习 |

笔记可以导出成不晃眼的「纸张手账」风格 PDF 和 Word：每节一个居中大标题，每个知识点一张带页码的卡片，例题和自测单独成框，电脑上装了手写风字体（霞鹜文楷 / 楷体）就会用上（[PDF 样例](examples/os-scheduling/visuals/cram-notes.pdf)）。带调用栈的逐行代码跟踪见 [examples/templates](examples/templates/)。

## 示例

每个示例都包含输入、对话记录、全部输出文件和截图。材料是本项目自编的，没有使用真实课件。

| 示例 | 科目 | 路线 |
|---|---|---|
| [dsa-cram](examples/dsa-cram/) | 数据结构：排序与图（英文 PDF） | 临考，4 小时 |
| [os-scheduling](examples/os-scheduling/) | 操作系统：CPU 调度（中文 PPTX + 往年题） | 长期，4 周（另附临考和快速上手） |
| [net-quickstart](examples/net-quickstart/) | 计算机网络：TCP 传输层（中文笔记） | 快速上手 |

## 工作原理

1. `extract_slides.py` 逐页读取 PDF、PPTX、TXT、Markdown，保留页码、演讲者备注、加粗和考试关键词；没有文字的页存成图片交给模型看，并列出来。
2. 模型写出每个知识点都带页码的知识点树；`knowledge_map.py` 校验（页码存在、没有循环依赖、补充内容已标注）并画图。
3. `priority_list.py` 排考点优先级，把「材料明确」和「推断」分开；有往年题时重新排序并列出每一处变化。
4. `study_plan.py` 排路线；`algo_steps.py`、`code_trace.py`、`study_sheets.py` 做可视化；`export_notes.py` 导出 PDF 和 Word。

脚本只用 Python 标准库。详见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)。

## 已知限制

- 考点优先级是根据材料信号推断的，不能预测考试。
- 每个知识点的时间估算是经验值，还没有用真实学生的数据校准。
- 扫描版课件需要模型看页面图片；不能看图时这些页会被列为未读。
- PDF 导出依次用 Chrome、reportlab、可打印的 HTML；导出里的图需要本机有 mermaid-cli。
- 目前的评测是开发者模型在开发环境里跑的（[报告](evals/REPORT.md)），还不是盲测，也还没有学生试用。

## 隐私

- 你的材料只在 Skill 运行的环境里处理，脚本从不联网。
- 导出 PDF 时的无头 Chrome 关闭了后台联网；图只用本机的 mermaid-cli 渲染，不发给在线服务。
- 生成的 HTML 是单文件，没有外部请求。
- `code_trace.py` 会运行你给的 Python 代码（独立进程，10 秒超时）。它不是沙箱，只跟踪你自己愿意运行的学习代码。

详情和问题报告方式见 [SECURITY.md](SECURITY.md)。

## 学术诚信

EzStudy 帮你理解、复习、自测。它不代写要评分的作业或实验报告，也不回答正在进行的测验：会换一组数字讲方法，并在之后帮你检查答案。考点以老师说的为准。详见 [docs/INTEGRITY.md](docs/INTEGRITY.md)。

## 路线图

- v0.1：三种路线、六种可视化模板、数据结构 / 操作系统 / 网络的学科指南、PDF 和 Word 导出。（当前版本）
- 之后：在 claude.ai 里盲测、学生试用、更多学科（数据库、计算机组成深入）、GitHub Pages 样例画廊。

## 参与贡献

欢迎提 issue 和 PR。请：

- 运行 `python -m unittest discover -s tests`；改动行为时在 [evals/](evals/README.md) 里新增或更新评测；
- 只使用自己写的或开放授权的材料，不要用真实课件；
- 脚本保持只用 Python 标准库。

进度记录：[docs/PROGRESS.md](docs/PROGRESS.md) · 更新日志：[CHANGELOG.md](CHANGELOG.md)

## 许可证

[MIT](LICENSE)
