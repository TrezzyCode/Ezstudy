# 对话记录

以下是为展示本示例生成过程而还原的对话。材料是为本项目编写的 15 页讲义（`input/dsa-sorting-graphs.pdf`），没有使用真实课程的课件。

---

**学生**（附上 `dsa-sorting-graphs.pdf`）

> 明天早上考试，今晚我大约有 4 小时。帮我复习一下。

**EzStudy**

1. 逐页读取 PDF（`extract_slides.py`）：共 15 页，均含文本，在 p.3, 5, 6, 10, 12, 14 找到考试相关信号 → `extracted.md`。
2. 判断：时间（今晚）和目标（考试）都已明确，因此不再追问。路线为 **考前速复**。
3. 编写带页码引用的知识树（`knowledge-tree.json`），检查后绘制地图（`knowledge-map.html`）。
4. 排列考试复习重点，区分课件明确说明的内容和推断（`priority-list.md`）。
5. 将 4 小时分成若干时段，安排休息、限时模拟测试和最后复习（`cram-plan.md`）。
6. 按课程约定运行算法生成过程记录：Lomuto 分区（p.5）、按字母顺序访问邻居（p.10）（`visuals/*.html`、`visuals/*.md`）。
7. 制作排序对比表（`visuals/compare.html`）和一页 A4 速查表（`visuals/cheatsheet.html`）。
8. 回复速复笔记：[`cram.md`](cram.md)，最后询问是否导出为 PDF 或 Word。

**学生**

> 两种都要

**EzStudy**

使用 `export_notes.py` 导出：[`cram-notes.pdf`](cram-notes.pdf) 和 [`cram-notes.docx`](cram-notes.docx)。

**学生**（模拟测试后）

> 第 2 题我算的是 1 2 | 6 9 5？

**EzStudy**（对照 `mock-answers.md` 检查）

> 接近了，但枢轴是 5，最终应位于较小和较大的元素之间。扫描后，2 和 1 在左边（位置 0–1），所以把枢轴交换到位置 2：2 1 **5** 6 9。你的数组把 5 放在最后，说明漏了最后一次交换。重做最后一步，对照 `mock-answers.md` 中的第 7 步。
