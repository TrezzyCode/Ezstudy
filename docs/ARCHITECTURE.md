# EzStudy 架构说明

> 状态：阶段 2（2026-12-18）。定位已确认为方案 A：「CS 课程的可视化复习包」，临考路线优先打磨。

## 一句话

丢进老师的 slide，得到一套可视化的学习材料，并按你剩下的时间选路线。

## 目录结构

```text
Ezstudy/                         # GitHub 仓库
├─ skills/ezstudy/               # 可安装的 Skill 本体（打包、上传的只有这一层）
│  ├─ SKILL.md                   # 触发条件、总流程、路线选择规则、质量与诚信规则
│  ├─ references/                # 按需读取的细节
│  │  ├─ knowledge-tree.md       # 知识点树 JSON 格式与规则
│  │  ├─ exam-prioritization.md  # 考点优先级信号
│  │  ├─ modes.md                # 三条路线：选择、切换、每步做法与产出
│  │  ├─ pedagogy.md             # 学习方法的证据与出处（检索练习、间隔、交错）
│  │  ├─ visual-templates.md     # 6 种可视化模板：何时用、命令、输入格式、约定
│  │  ├─ cs-topics/              # 6 个学科：常考内容、题型、推荐模板
│  │  ├─ quality-and-integrity.md # 质量规则、输出长度、学术诚信、识别进行中的测验、隐私
│  │  ├─ no-script-fallback.md   # 不能运行脚本时的流程
│  │  └─ export.md               # PDF / Word 导出
│  ├─ scripts/
│  │  ├─ extract_slides.py       # PDF/PPTX/TXT/MD → 逐页 JSON + Markdown；读不到的页存成图片
│  │  ├─ knowledge_map.py        # 校验知识点树 → Mermaid + 单文件 HTML
│  │  ├─ priority_list.py        # 知识点树 → 考点优先级清单；可用往年题重新排序
│  │  ├─ study_plan.py           # 知识点树 → 临考时间块 / 快速上手路径 / 长期计划
│  │  ├─ algo_steps.py           # 实际运行算法 → 逐步动画页（排序、查找、BFS/DFS、Dijkstra、LCS、背包）
│  │  ├─ code_trace.py           # 实际运行 Python（独立进程、限时）→ 逐行跟踪表 + 调用栈
│  │  ├─ study_sheets.py         # 对比总表、一页 A4 速记表
│  │  ├─ export_notes.py         # Markdown 笔记 → PDF（Chrome 或 reportlab）/ Word（标准库）
│  │  └─ _common.py              # 模板填充、JSON 安全嵌入
│  └─ assets/templates/
│     ├─ base.css                # 共用设计变量与组件，脚本内联进每个页面
│     └─ knowledge-map / algo-steps / code-trace / compare / cheatsheet .html
├─ docs/                         # ARCHITECTURE、DESIGN、PROGRESS、INTEGRITY
│  ├─ brand/                     # logo、社交分享图、演示 GIF 的源文件与录制脚本
│  └─ images/                    # README 用的演示 GIF
├─ examples/                     # 完整示例：dsa-cram（临考）、os-scheduling（长期）、net-quickstart（快速上手）、templates
├─ tests/                        # 单元测试与自编测试课件
├─ evals/                        # 评测集：evals.json、check.py、每轮运行记录、REPORT.md
└─ README.md  README.zh-CN.md  LICENSE  SECURITY.md  CHANGELOG.md
```

**与原计划的差异**：原计划把 SKILL.md 放在仓库根目录。改为 `skills/ezstudy/`，原因是 Skill 被上传或安装时会带上整个文件夹，examples、tests、docs 放进去只会增加体积和误读风险；`npx skills add TrezzyCode/Ezstudy` 会自动在 `skills/` 下找到它。`templates/` 按 [Agent Skills 规范](https://agentskills.io/specification) 改放在 `assets/templates/`。

## 数据流

```mermaid
flowchart TB
  A["输入：slide / 笔记 / 一句话目标"] --> B{"能运行脚本？"}
  B -- 能 --> C["extract_slides.py<br/>逐页文字、备注、加粗、考试关键词、未读页"]
  B -- 不能 --> D["直接读附件<br/>pptx 请用户转 PDF 或粘贴"]
  C --> E["诊断：一次问完 4 件事"]
  D --> E
  E --> F["知识点树 JSON<br/>章 → 主题 → 知识点，带页码与重要度"]
  F --> G["推荐路线：临考 / 快速上手 / 长期"]
  G --> H["生成可视化材料"]
  F -. 切换路线时复用 .-> H
  H --> I["自检：页码、补充标记、推断声明"]
  I --> J["询问是否导出 PDF / Word"]
```

知识点树是全部产出的唯一数据源。换路线、加模板都只读这棵树，不重新解析材料。

## 关键设计决策

| 决策 | 理由 |
|---|---|
| 脚本只用 Python 标准库；PDF 依次尝试 pdfplumber → pypdf → pdftotext | 在 claude.ai、Cowork、Claude Code、API（不能装包）里都能跑；PPTX 直接解析 XML，不依赖 python-pptx |
| 模型写知识点树，脚本负责校验与绘图 | 页码是否存在、依赖是否成环、引用的页是否读到，这些由脚本确定性检查，不靠模型自觉 |
| 知识地图用「主题框包含知识点 + 只有『先学』一种箭头」 | 早期版本把层级边和依赖边画在一起，图像一团乱麻；一张图只讲一件事 |
| 超过 30 个知识点自动拆成总览图 + 每章一张 | 保持单张图可读 |
| HTML 单文件、内联 CSS/JS、数据用 `textContent` 渲染 | 离线可用、无隐私外泄、防止材料里的文字被当成 HTML 执行 |
| 重要度区分 `explicit`（材料明确）与 `inferred`（推断） | 满足「不把推断说成确定」的约束 |
| 脚本给每页打「考点信号」分，但只作提示；最终重要度由模型按知识点判断并写明依据 | 一页可能有一个重点和几个次要点，按页打分不能直接当结论 |
| 读不到的页渲染成 PNG 让模型看图，装了 Tesseract 时顺便 OCR | 多模态模型本身就是最好的 OCR；不能看图时明确列出页码，不猜 |
| 往年题按知识点标题与 `keywords` 匹配，命中即升为高并记为 `explicit`，列出每一处变化 | 用户补充的信息优先；变化必须可追溯。按词匹配会漏掉不点名的题，SKILL 要求模型再人工核对 |
| 评测分两层：`check.py` 做机械检查（页码存在、长度、关键词、Mermaid 能渲染、答案没泄露），其余期望人工逐条评分并写依据 | 能用脚本判断的不靠人眼；判断不了的（路线是否合理、语气）留证据，方便复核 |
| 学术诚信写进 SKILL.md 规则，而不是只放在 README | 模型只读 SKILL.md；识别进行中测验的信号（倒计时、第 N 题、提交按钮）列成清单，避免凭感觉 |
| SKILL.md 用英文，触发词中英双语，输出跟随用户语言 | 英文指令对各模型最稳定，也方便进入英文合集 |

## 环境兼容

| 环境 | 读取 | 可视化 | 导出 |
|---|---|---|---|
| Cowork / claude.ai（开启代码执行） | 运行脚本 | Mermaid + HTML 文件 | 脚本生成 PDF / Word |
| Claude Code 及其他 Agent | 运行脚本 | Mermaid + HTML 文件 | 同上 |
| 不能运行脚本的对话 | 直接读 PDF；PPTX 请用户转换或粘贴 | 模型手写 Mermaid，渲染失败时用 Markdown 表格 | HTML 打印为 PDF；Word 视环境能力 |

注意：claude.ai 上的 Skill 本身要求开启「代码执行与文件创建」，所以「不能运行脚本」主要出现在 API 环境、脚本出错，或用户把 SKILL.md 当提示词贴到别的工具里。

## 笔记导出（PDF / Word）

需求来源：用户在 2026-12-18 提出。

- **触发**：每次生成学习笔记后，询问一次「要不要导出 PDF、Word 或两者」，不反复追问。
- **观感**：简洁、不晃眼。暖白与浅灰底、近黑正文、一个低饱和强调色；重要度用浅色标签而非大色块；不用渐变与彩色页面背景。
- **PDF 的小设计**：标题下一条细强调线、章节标题前的小色块标记、页脚放课程名与页码。
- **一致性**：HTML、PDF、Word 共用 [DESIGN.md](DESIGN.md) 里的设计变量。
- **实现计划**：PDF 由同一份 HTML 加打印样式生成（有无头浏览器时脚本直接输出，没有时让用户用浏览器「打印为 PDF」）；Word 用 python-docx 按同一套变量排版，缺库时退化为指引。脚本在阶段 5 与模板库一起交付，当前 `references/export.md` 先给出规则。

## 待实测（阶段 2 无法在本环境验证）

- claude.ai 对话中 Mermaid 代码块能否直接渲染（帮助文档未点名 Mermaid）。
- 开启代码执行后，claude.ai 对话能否上传 PPTX 并交给脚本读取。
- Cowork 中脚本输出文件的下载体验。

## 规范依据

- [Agent Skills 规范](https://agentskills.io/specification)：`name` ≤64 字符小写连字符且与目录同名，`description` ≤1024 字符；SKILL.md 建议 <500 行，引用只保留一层。
- [Anthropic Skill 编写最佳实践](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)：description 用第三人称，写清「做什么 + 何时用」；`name` 不能含 `claude`、`anthropic`。
- 本仓库的 Skill 已通过官方 `skills-ref` 校验（0 错误）。
