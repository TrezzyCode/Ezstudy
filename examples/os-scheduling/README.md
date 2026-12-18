# 示例：操作系统 · CPU 调度

最小流程「读取 → 诊断 → 知识地图」的完整输入与输出。课件是本项目自编的 9 页 PPTX（`tests/fixtures/os-scheduling.pptx`），第 8 页故意只有图形，用来演示「未读页」提示。

| 文件 | 来源 |
|---|---|
| `extracted.json` / `extracted.md` | `extract_slides.py` 的输出 |
| `knowledge-tree.json` | 模型按 `references/knowledge-tree.md` 写出的知识点树 |
| `knowledge-map.mmd` / `knowledge-map.html` | `knowledge_map.py` 的输出 |
| `knowledge-map.png` | 用 mermaid-cli 渲染的预览图 |
| `unread-pages/s1-p8.png` | 第 8 页读不到文字，脚本把它存成图片供模型看图识别 |
| `priority-list.md` | `priority_list.py` 输出的考点优先级清单 |
| `past-paper/`、`priority-list-with-past-paper.md` | 加入自编往年题（`tests/fixtures/os-past-paper.md`）后重新排序，末尾列出每一处变化 |
| `routes/knowledge-tree-reranked.json` | 往年题重新排序后的知识点树（`priority_list.py --tree-out`） |
| `routes/cram-plan.md`、`quick-plan.md`、`long-plan.md` | `study_plan.py` 三种路线的原始输出 |
| `visuals/compare.*` | 对比总表：FCFS / SJF / RR（`study_sheets.py compare`），每行带来源页 |
| `visuals/cheatsheet-draft.json` → `visuals/cheatsheet.*` | 一页速记表：先从知识点树起草，再人工精简；打印为一页 A4 |
| `visuals/process-states.mmd` / `.png` | 状态图示例：进程五状态（不在这份课件里，作为模板示范） |
| `visuals/cram-notes.pdf` / `.docx` | 临考示例笔记导出的 PDF 与 Word（`export_notes.py`） |
| `routes/cram.md`、`quick.md`、`long.md` | 三种路线的完整示例回复（模型在脚本输出之上写出的学习材料）；其中的计算都用脚本核对过 |

![知识地图](knowledge-map.png)

复现（在仓库根目录运行）：

```bash
python skills/ezstudy/scripts/extract_slides.py tests/fixtures/os-scheduling.pptx --out-dir examples/os-scheduling
python skills/ezstudy/scripts/knowledge_map.py examples/os-scheduling/knowledge-tree.json \
  --extraction examples/os-scheduling/extracted.json --out-dir examples/os-scheduling
python skills/ezstudy/scripts/extract_slides.py tests/fixtures/os-past-paper.md --out-dir examples/os-scheduling/past-paper
python skills/ezstudy/scripts/priority_list.py examples/os-scheduling/knowledge-tree.json \
  --extraction examples/os-scheduling/extracted.json \
  --past-papers examples/os-scheduling/past-paper/extracted.json \
  --out examples/os-scheduling/priority-list-with-past-paper.md \
  --tree-out examples/os-scheduling/routes/knowledge-tree-reranked.json
T=examples/os-scheduling/routes/knowledge-tree-reranked.json
python skills/ezstudy/scripts/study_plan.py cram  $T --hours 4 --start "2026-12-18 19:00" --out examples/os-scheduling/routes/cram-plan.md
python skills/ezstudy/scripts/study_plan.py quick $T --targets p8 --out examples/os-scheduling/routes/quick-plan.md
python skills/ezstudy/scripts/study_plan.py long  $T --weeks 4 --per-day 1 --start 2026-12-21 --out examples/os-scheduling/routes/long-plan.md
python skills/ezstudy/scripts/study_sheets.py compare examples/os-scheduling/visuals/compare.json \
  --out examples/os-scheduling/visuals/compare.html --md examples/os-scheduling/visuals/compare.md
python skills/ezstudy/scripts/study_sheets.py cheatsheet --tree $T --draft-out examples/os-scheduling/visuals/cheatsheet-draft.json
python skills/ezstudy/scripts/study_sheets.py cheatsheet examples/os-scheduling/visuals/cheatsheet.json \
  --out examples/os-scheduling/visuals/cheatsheet.html --md examples/os-scheduling/visuals/cheatsheet.md
python skills/ezstudy/scripts/export_notes.py examples/os-scheduling/routes/cram.md --course "操作系统 · CPU 调度（第 5 章）" \
  --pdf examples/os-scheduling/visuals/cram-notes.pdf --docx examples/os-scheduling/visuals/cram-notes.docx
```
