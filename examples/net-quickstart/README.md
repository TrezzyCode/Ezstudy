# 示例：计算机网络 · 传输层 · 快速上手

**输入**：本项目自编的 2 页中文笔记（[`input/net-tcp-notes.md`](input/net-tcp-notes.md)）。
**提问**：「下周要用 socket 写一个文件传输的小程序，这章笔记里我需要搞懂哪些？」
**路线**：快速上手。完整过程见 [`conversation.md`](conversation.md)，另有[英文翻译](conversation.en.md)。

| 截图 | |
|---|---|
| ![学习路径](screenshots/quick-path.png) | ![TCP 连接的一生](screenshots/tcp-lifecycle.png) |
| 从目标倒推的学习路径（目标：TIME_WAIT、发送窗口） | 握手、传输、挥手、TIME_WAIT，每一段标了页码 |
| ![对比表](screenshots/compare.png) | |
| 流量控制 vs 拥塞控制，橙色行是最常考的区别 | |

## 文件

| 文件 | 内容 | 由谁生成 |
|---|---|---|
| `extracted.json` / `.md` | 逐页文字 | `extract_slides.py` |
| `knowledge-tree.json`、`knowledge-map.*` | 10 个知识点与知识地图 | 模型写树，`knowledge_map.py` 校验并画图 |
| `quick-plan.md` | 学习路径表 + 流程图 | `study_plan.py quick --targets n4,n7` |
| `visuals/quick-path.*` | 路径流程图 | 从 `quick-plan.md` 取出，mermaid-cli 渲染 |
| `visuals/tcp-lifecycle.*` | 时序图 | 模型按 `references/visual-templates.md` 写，mermaid-cli 渲染 |
| `visuals/compare.*` | 对比总表 | `study_sheets.py compare` |
| `demo_tcp.py` | 只在本机运行的最小例子，输出已贴进笔记 | 模型编写并实际运行 |
| `quick.md` | 回复：快速上手笔记（含术语表、自测与答案） | 模型 |
| `quick-notes.md` | 去掉对话句的 `quick.md`，也就是实际导出的内容 | 模型 |
| `quick-notes.pdf` | 导出的 PDF | `export_notes.py` |

## 复现（在仓库根目录运行）

```bash
S=skills/ezstudy/scripts; E=examples/net-quickstart
python $S/extract_slides.py $E/input/net-tcp-notes.md --out-dir $E
python $S/knowledge_map.py $E/knowledge-tree.json --extraction $E/extracted.json --out-dir $E
python $S/study_plan.py quick $E/knowledge-tree.json --targets n4,n7 --out $E/quick-plan.md
python $S/study_sheets.py compare $E/visuals/compare.json --out $E/visuals/compare.html --md $E/visuals/compare.md
python $E/demo_tcp.py
python $S/export_notes.py $E/quick-notes.md --course "计算机网络 · 传输层（第 3 章）" --pdf $E/quick-notes.pdf
```
