# 对话记录

还原的一次对话，展示这个示例是怎么生成的。课件是本项目自编的 9 页 PPTX（`tests/fixtures/os-scheduling.pptx`），往年题也是自编的。

---

**学生**（附上 `os-scheduling.pptx`）

> 操作系统期末在 4 周后，这一章想真正学懂，每天能学 1 小时。

**EzStudy**

1. 逐页读取课件（`extract_slides.py`）：9 页，第 8 页只有图形，没有文字，存成图片看过后说明「没有新知识点」→ `extracted.md`、`unread-pages/`。
2. 诊断：时间（4 周、每天 1 小时）和目标（学懂）都给了，不再追问。路线选**长期学习**。
3. 写出带页码的知识点树（`knowledge-tree.json`），校验后画知识地图（`knowledge-map.html`）。
4. 列出考点优先级，区分「材料明确」和「推断」（`priority-list.md`）。
5. 排 4 周计划：前 3 周按课程顺序、先学前置；第 4 周是机动周和模拟卷；复习日间隔逐渐拉长（`routes/long-plan.md`，含甘特图）。
6. 只展开第 1 周：概念图、每天怎么用、周末自测、闪卡（`routes/long.md`）。

**学生**（附上 `os-past-paper.md`）

> 这是去年的期末题。

**EzStudy**

用往年题重新排序（`priority_list.py --past-papers`）：FCFS、RR、甘特图画法从中升到高，并逐条列出变化（`priority-list-with-past-paper.md`）。说明往年题只是信号，不代表今年会重复，以老师为准。

**学生**（一周后）

> 第 1 周学完了，开始第 2 周。

**EzStudy**

展开第 2 周（SJF、RR、优先级与老化、平均等待时间手算），先用第 1 周的闪卡做 5 分钟回忆，再学新内容。三种算法学完后生成对比总表（`visuals/compare.html`）。

**学生**

> 考前给我一页速记表，导出 PDF 和 Word。

**EzStudy**

生成一页 A4 速记表（`visuals/cheatsheet.html`），并导出笔记：`visuals/cram-notes.pdf`、`visuals/cram-notes.docx`。
