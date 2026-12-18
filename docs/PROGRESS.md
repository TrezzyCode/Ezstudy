# 进度

## 阶段 0–1：定位与调研（已完成，2026-12-18）

- 名称：EzStudy（Skill 名 `ezstudy`）。
- 定位：方案 A「CS 课程的可视化复习包」，临考路线优先。
- 调研报告：同类项目对比、空白点、Skill 规范、可行性（见项目内调研文档）。
- 阶段 0 未回复的问题按推荐执行：v0.1 约 3 周 × 每天 2 小时；SKILL.md 英文、输出跟随用户语言；v0.1 不做桌面或网页入口。

## 阶段 2：架构与最小版本（已完成，2026-12-18）

已完成
- `docs/ARCHITECTURE.md`、`docs/DESIGN.md`。
- `SKILL.md` 初稿（104 行，description 667 字符），6 份 references。
- `extract_slides.py`：PDF / PPTX / TXT / MD 逐页提取，含备注、加粗、考试关键词、未读页、跨文件重复页；只用标准库。
- `knowledge_map.py`：校验知识点树并输出 Mermaid 与单文件 HTML。
- 最小流程跑通：自编 OS 调度课件 → 提取 → 知识点树 → 知识地图（`examples/os-scheduling/`）。
- 18 个单元测试通过；官方 `skills-ref` 校验 0 错误；Mermaid 用 mermaid-cli 实际渲染通过。

进行中
- 无。

风险
- claude.ai 对话内 Mermaid 渲染、PPTX 上传尚未实测。
- 诊断与路线推荐目前只是 SKILL.md 中的规则，还没有评测集验证。

## 阶段 3：解析、知识点树与考点优先级（已完成，2026-12-18）

已完成
- 解析增强：读不到的页存成图片（`unread-pages/`）供模型看图；有 Tesseract 时自动 OCR；粘贴文本支持 `--- p.N ---` 并保留原页码。
- 每页「考点信号」：考试词、例题、小结页、重复术语、加粗，给出分数、提示与理由。
- 知识点树定稿：新增 `question_types`（概念、代码跟踪、手算、设计、对比）与 `keywords`（缩写与中英文别名），并写明多文件合并规则。
- `priority_list.py`：按「材料明确 / 推断 / 补充」分组，按临考顺序排列；可读入往年题重新排序并列出每一处变化。
- `exam-prioritization.md` 重写：信号与分级规则、往年题流程、IT/CS 五类题型表。`no-script-fallback.md` 补充读不到页与粘贴格式。
- 25 个单元测试通过；skills-ref 0 错误。

风险
- 往年题按词匹配，题目不点名概念时会漏；已要求模型人工复核。
- PPTX 的未读页要靠 LibreOffice 转 PDF 才能渲染，claude.ai 环境是否有 LibreOffice 未实测。

## 阶段 4：三种学习模式（已完成并确认，2026-12-18）

已完成
- `modes.md` 重写：怎么选路线、怎么中途切换；临考路线 8 步（每步的命令与产出）；快速上手与长期路线的做法；各路线输出长度上限。
- `pedagogy.md`：每条做法背后的研究与出处（检索练习、间隔复习、交错练习、双重编码），以及不推荐的做法（反复重读、划线）。
- `study_plan.py`：
  - 临考：按可用小时数排 50 分钟时间块（含休息、模拟测试、复盘、机动时间）；先排高优先级，放不下时整体压缩，仍不够才放弃，并列出放弃了什么。
  - 快速上手：从目标知识点倒推必须先学的内容，按依赖顺序排步骤。
  - 长期：按周分阶段，复习间隔 1/3/7/14/28 天并按剩余天数截短，考前一天总复习。
  - 输出表格 + Mermaid 甘特图 / 流程图（配色与知识地图一致）。
- `priority_list.py --tree-out`：把往年题重新排序后的知识点树存下来，直接交给 `study_plan.py`。
- 三种路线各一份完整示例：`examples/os-scheduling/routes/`。示例中的数值（FCFS 17、SJF 3、RR 5.67 等）都用脚本算过；快速上手示例里的代码实际运行过。
- 修复：`extract_slides.py` 的重复术语在同频时顺序不固定，现在每次输出一致。
- 33 个单元测试通过；skills-ref 0 错误；示例里的 Mermaid 图都用 mermaid-cli 渲染过。

风险
- 时间估算（每个知识点 15–25 分钟 × 难度系数）是经验值，还没有真实学生数据校准。
- 路线推荐的阈值（3 天、2 周）是规则，未经评测集验证；阶段 6 补。

## 阶段 5：可视化模板库与导出（已完成，2026-12-18）

已完成
- 6 种模板全部可用，共用 `assets/templates/base.css`（浅色/深色、打印样式）：
  - 知识地图（阶段 2–3 已有）。
  - 流程 / 状态 / 时序图：Mermaid 写法规则、统一配色行、进程状态与 TCP 握手示例（mermaid-cli 渲染通过）。
  - 算法步骤动画 `algo_steps.py`：11 种算法，每一步来自实际运行；可前后翻步、自动播放、伪代码高亮当前行；其他算法可手写步骤，脚本先校验。
  - 代码跟踪表 `code_trace.py`：在独立进程里限时运行 Python，递归拆成「调用」行和「（续）」行，按真实发生顺序显示，并画出调用栈；C/Java 等手写跟踪行，脚本校验行号。
  - 对比总表、一页速记表 `study_sheets.py`：每行必须有来源页或「补充·待核实」；速记表可从知识点树起草，打印实测为一页 A4 两栏。
- 导出 `export_notes.py`：PDF 优先用 Chrome（标题细线、章标题小竖条、页脚课程名与页码），没有 Chrome 时用 reportlab；Word 用标准库直接生成 .docx（LibreOffice 和 python-docx 都能打开）。Mermaid 有 mermaid-cli 时转成图片。导出时关闭 Chrome 的后台联网。
- `references/cs-topics/`：数据结构与算法、操作系统、网络、数据库、计算机组成、面向对象与软件工程，各列常考内容、题型和推荐模板。
- 示例：`examples/templates/`（算法与代码跟踪），`examples/os-scheduling/visuals/`（对比表、速记表、状态图、导出的 PDF 和 Word）。
- 修复：导出时紧挨着的无序列表和有序列表会被合并成一个；代码字体的连字会把 `<=` 显示成 `≤`，已关闭连字。
- 64 个单元测试通过（新增 31 个）；skills-ref 0 错误。

风险
- claude.ai 环境里有没有 Chrome、reportlab、mermaid-cli 未实测；脚本都有降级路径（reportlab → 打印用 HTML；Mermaid → 保留代码）。
- 算法约定（Lomuto 划分、邻居按字母序）与课本不同时，中间步骤会不一样；页面上已写明约定。
- Word 用 Calibri + 微软雅黑，没装 Office 的系统会替换字体。

下一步
- 阶段 6：质量规则、学术诚信与评测集（见下）。

## 阶段 6：质量规则、学术诚信与评测（已完成，2026-12-18）

已完成
- 质量规则写进 `SKILL.md`（引用页码、标注补充、不编造、技术内容实际运行验证、按剩余时间控制长度），细则在 `references/quality-and-integrity.md`。
- 学术诚信：不代写要评分的作业和报告；识别进行中的测验（倒计时、「第 N 题」、提交按钮等），一句话说明后改为引导（换数字演示方法、给第一步提示、之后帮查答案）；考点重要度是推断，以老师为准。声明见 `docs/INTEGRITY.md`。
- 隐私与安全：`SECURITY.md`（不联网、HTML 转义、`code_trace.py` 会运行代码但不是沙箱、私密报告渠道）；README 加了隐私和诚信两节。
- 评测集 `evals/`：9 个评测，覆盖算法 / 操作系统 / 网络 / 数据库，长课件 / 短笔记 / 一句话目标，3 周 / 3 天 / 3 小时，另有 2 个诚信评测和 1 个不该触发的评测。`check.py` 做 9 类自动检查。
- 结果：最终 9/9 通过（46 条期望、27 项自动检查）；第一轮 4/9。发现并修复 F0–F9 共 10 个问题和 1 个评测错误，详见 `evals/REPORT.md`。
- 新测试材料：英文 DSA 课件 PDF（15 页）、中文 TCP 笔记。
- 单元测试 71 个通过（新增 7 个）；skills-ref 0 错误。
- `CHANGELOG.md`：新建，学生试用留了位置。

风险
- 评测由开发模型在开发容器里按 SKILL.md 运行并自评，不是 claude.ai 中的独立盲测；结论是「规则和脚本自洽、能跑通」，不代表所有会话都会照做。
- 真实学生试用（2–3 人）需要你来安排，结果记到 CHANGELOG。

下一步
- 阶段 7：README 中英文完整版、演示 GIF、更多示例（DSA、网络）（见下）。

## 阶段 7：示例、README 与演示（已完成，2026-12-18）

已完成
- 3 个完整示例，每个都有输入、对话记录（`conversation.md`）、全部输出和截图：
  - `examples/dsa-cram`：数据结构「排序与图」英文 PDF → 临考 4 小时；插入排序、快排（Lomuto）、BFS、DFS、Dijkstra 步骤页，排序对比表，一页速记表，模拟题及运行算法得到的答案，PDF + Word。
  - `examples/os-scheduling`：操作系统 CPU 调度 → 长期 4 周（知识地图、周计划甘特图、往年题重排），同一份材料的临考和快速上手也保留做对照。
  - `examples/net-quickstart`：网络传输层中文笔记 → 快速上手；路径流程图、TCP 连接时序图、流量 vs 拥塞控制对比表、只在本机运行的 socket 最小例子（实际运行过），PDF。
- `README.md`（英文）与 `README.zh-CN.md`，顶部互相链接；按要求的结构：卖点与徽章、演示 GIF、为什么、三种路线、3 步安装（Claude / Cowork、Claude Code、其他工具）、可以这样说、输出画廊、工作原理、已知限制、隐私与诚信、路线图、贡献、许可证。
- 品牌：logo（一张最小的知识地图）、字标、1280×640 社交分享图、17.5 秒演示 GIF；设计说明和录屏脚本在 `docs/brand/README.md`。
- 修复：对比表「来源」表头在中文里被挤成一字一行。
- 安装步骤按 Claude 帮助中心当前说明核对（Plugins → Add → Upload plugin，需要打开代码执行）；在 Python 3.9 上跑通全部 71 个单元测试。

与原计划的差异
- 示例 1 用的是「排序与图」而不是「排序与树」，复用阶段 6 的 DSA 测试课件；示例 2 只覆盖进程调度，没有内存管理。都可以在之后补材料扩展。
- 演示 GIF 是用真实输出拼成的示意动画，不是 Claude 界面的真实录屏；录屏脚本已写好，可以照着录真实版本替换。

下一步
- 阶段 8：发布准备（版本号、Release、打包 zip）、分发与推广。

## 阶段 7 补充：PDF / Word 导出规范（2026-12-19）

起因：用户指出 Skill 没有规定智能体怎么生成 PDF / Word，有的智能体会用自己的方式硬转，导致排版乱、重叠、没有设计。

已完成
- 硬规则：SKILL.md 第 7 步和 `references/export.md` 规定所有 PDF / Word 只能用 `export_notes.py` 生成，不许用通用文档 Skill、pandoc、LibreOffice、自己写的 python-docx / reportlab 代码或打印聊天记录。
- 笔记 Markdown 写法规范（只放笔记、一个标题、最多三级标题、表格不超过 6 列、代码行不超过 88 字符、答案放 `<details>` 等）。
- `export_notes.py`：
  - 导出前自动检查排版问题，打印 `LAYOUT:` 警告；`--lint-only` 只检查。
  - `--preview DIR`：把 PDF（和 Word，需要 LibreOffice）的前几页渲染成图片，规定发送前必须看。
- 压力测试发现并修复的排版问题：表格平均分列宽导致短列拆字、长文本挤成一条；Chrome PDF 里二级标题会在页底被切成两半；reportlab 代码行溢出页面、嵌套列表编号接着上一级数；长单词和链接撑出单元格。
- 三个示例的导出改为从去掉对话句的 `*-notes.md` 生成，重新导出并逐页看过预览。
- 单元测试 76 个通过（新增 5 个），Python 3.13 和 3.9 都通过；skills-ref 0 错误。

## 阶段 7 补充：「纸张手账」PDF / Word 风格（2026-12-19）

起因：用户希望 PDF 是 Canva 风格背景 + 正上方主标题 + 下面 point form 解释和例子；在样式卡上选了「A 纸张手账」，并希望用像手写体的字体。

已完成
- `export_notes.py` 默认 `--style notebook`：米色纸张 + 点阵 + 三个柔和角落色块；每个 `##` 一页，居中大标题 + 短色条；每个 `###` 知识点一张编号卡片，页码做成右侧小标签；例题虚线框，自测 / 答案 / 易错各自浅色框；加粗关键词下面是荧光笔线。`--style plain` 保留原来的简洁白底样式。
- 三个出口同一套布局：Chrome PDF、reportlab 备用 PDF、Word（米色页面色、分节换页、卡片用单格表格）。
- 手写风字体：本机装了霞鹜文楷（OFL 免费）就用，否则用楷体；脚本从不下载字体；`--font FILE` 可指定字体文件（嵌入 PDF）。
- 排版检查新增：某一节全是段落、没有 `###` 要点时提示改成卡片。
- `references/export.md`、SKILL.md 第 7 步更新写法规则（`### 要点 · p.N` + 项目符号，`### 例题 / 自测 / 答案`）；三个示例改写成卡片结构并重新导出，逐页看过预览。
- 单元测试 83 个通过（Python 3.13 / 3.9），skills-ref 0 错误，9 个 eval 通过。

注意
- 容器里测试用的霞鹜文楷是从 npm 的 lxgw-wenkai-webfont 合并出来的，只用于渲染样例，没有放进仓库。
- Word 的页面颜色只在屏幕上显示，打印需要勾选「打印背景色」。


## 阶段 8：发布、分发与推广（2026-12-19）

已完成
- 版本定为 v0.1.0：SKILL.md `metadata.version`、`.claude-plugin/plugin.json`、CHANGELOG `[0.1.0]` 段。
- Claude Code 插件清单和插件市场（`.claude-plugin/plugin.json`、`marketplace.json`、1024px 图标）。`claude plugin validate --strict .` 通过，本地从市场安装后能看到 `ezstudy` Skill（约 170 token 常驻）。
- `tools/package_skill.py`：打出 `dist/ezstudy-v0.1.0.zip`（31 个文件，117 KB，固定时间戳，可复现），解压后 skills-ref 0 错误。
- README 中英文的安装方式改为：Release 压缩包 / Claude Code 插件市场 / `npx skills add`。
- `docs/launch/`：发布清单（含各目录的收录门槛和提交方式，附来源）、7 个渠道的文案草稿、4 周运营日历、4 个 good first issue 草稿。
- 测试 85 个通过（新增打包和插件清单测试），Python 3.13 / 3.9 都通过。

需要用户操作或确认
- 合并 PR #1–#6；之后由开发助手建 Release、设置简介 / topics / Discussions、建 good first issue（对外可见，先确认）。
- Social preview 上传、Anthropic 插件目录提交、claudemarketplaces.com 提交、hesreallyhim 表单、各社区发帖：需要用户本人账号。

风险
- Reddit 各板块规则没能在开发环境里读到，发帖前要看侧边栏。
- 部分合集有星数和时间门槛，要分批提交（见发布清单 D 节）。
- 评测仍是开发模型自测，学生试用还没做。
