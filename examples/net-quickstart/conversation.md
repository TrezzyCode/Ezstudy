# 对话记录

还原的一次对话，展示这个示例是怎么生成的。材料是本项目自编的 2 页传输层笔记（`input/net-tcp-notes.md`），不是真实课件。

---

**学生**（附上 `net-tcp-notes.md`）

> 下周要用 socket 写一个文件传输的小程序，这章笔记里我需要搞懂哪些？

**EzStudy**

1. 逐页读取笔记（`extract_slides.py`）：2 页，都有文字 → `extracted.md`。
2. 诊断：目标是「下周能用」，不是考试，所以不再追问考试时间。路线选**快速上手**。
3. 写出带页码的知识点树（`knowledge-tree.json`），校验后画知识地图（`knowledge-map.html`）。
4. 从目标倒推学习路径：目标是 TIME_WAIT（程序重启会遇到）和发送窗口（一次能发多少），先学它们的前置（`quick-plan.md`，流程图 `visuals/quick-path.png`）。
5. 画连接一生的时序图（`visuals/tcp-lifecycle.png`）和「流量控制 vs 拥塞控制」对比表（`visuals/compare.html`）。
6. 写一个只在本机运行的最小例子 `demo_tcp.py`，实际运行并把输出贴进笔记。
7. 回复快速上手笔记：[`quick.md`](quick.md)，末尾询问是否导出 PDF / Word。

**学生**

> PDF

**EzStudy**

用 `export_notes.py` 导出：[`quick-notes.pdf`](quick-notes.pdf)。

**学生**

> SO_REUSEADDR 是你们笔记里的吗？

**EzStudy**

> 不是，笔记里没有讲，所以我标了「补充·待核实」。它是 socket 选项，作用是让服务器在旧连接还处于 TIME_WAIT 时也能重新绑定同一个端口。可以查你用的语言的 socket 文档确认，比如 Python 的 `socket` 模块文档。
