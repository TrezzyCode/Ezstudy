# 示例：算法步骤动画与代码跟踪表

不依赖具体课程的模板示例。每个 `.html` 都是单文件页面，直接用浏览器打开；`.md` 是同一内容在对话里的文字版。所有步骤都是脚本实际运行算法或代码得到的。

| 文件 | 命令 | 核对 |
|---|---|---|
| `quick.html` / `.md` | `algo_steps.py quick --data 3,7,8,5,2,1,9,5,4` | 结果为 1 2 3 4 5 5 7 8 9；Lomuto 划分 |
| `bfs.html` / `.md` | `algo_steps.py bfs --graph "A-B,A-C,B-D,C-D,D-E" --start A` | 访问顺序 A B C D E |
| `dijkstra.html` / `.md` | `algo_steps.py dijkstra --graph "A-B:4,A-C:1,C-B:2,B-D:1,C-D:5,D-E:3" --start A` | 距离 A0 B3 C1 D4 E7 |
| `lcs.html` / `.md` | `algo_steps.py lcs --a ABCBDAB --b BDCABA` | LCS = BCBA，长度 4（与 CLRS 第 15 章例子一致） |
| `knapsack.html` / `.md` | `algo_steps.py knapsack --weights 1,3,4,5 --values 1,4,5,7 --capacity 7` | 选物品 2、3，价值 9 |
| `fact-trace.html` / `.md` | `code_trace.py fact.py --call "print(fact(3))"` | 递归按发生顺序显示，输出 6 |

| 快速排序 | Dijkstra |
|---|---|
| ![快速排序](quick.png) | ![Dijkstra](dijkstra.png) |
| **LCS 表格** | **代码跟踪 + 调用栈** |
| ![LCS](lcs.png) | ![代码跟踪](fact-trace.png) |

复现：在仓库根目录运行 `python skills/ezstudy/scripts/<脚本> ... --out examples/templates/<文件>.html --md examples/templates/<文件>.md`。
