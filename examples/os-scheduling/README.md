# 示例：操作系统 · CPU 调度

最小流程「读取 → 诊断 → 知识地图」的完整输入与输出。课件是本项目自编的 9 页 PPTX（`tests/fixtures/os-scheduling.pptx`），第 8 页故意只有图形，用来演示「未读页」提示。

| 文件 | 来源 |
|---|---|
| `extracted.json` / `extracted.md` | `extract_slides.py` 的输出 |
| `knowledge-tree.json` | 模型按 `references/knowledge-tree.md` 写出的知识点树 |
| `knowledge-map.mmd` / `knowledge-map.html` | `knowledge_map.py` 的输出 |
| `knowledge-map.png` | 用 mermaid-cli 渲染的预览图 |

![知识地图](knowledge-map.png)

复现（在仓库根目录运行）：

```bash
python skills/ezstudy/scripts/extract_slides.py tests/fixtures/os-scheduling.pptx --out-dir examples/os-scheduling
python skills/ezstudy/scripts/knowledge_map.py examples/os-scheduling/knowledge-tree.json \
  --extraction examples/os-scheduling/extracted.json --out-dir examples/os-scheduling
```
