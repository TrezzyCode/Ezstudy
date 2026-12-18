### print(fact(3))

| # | 行 | 代码 | 函数 | 变量变化 | 输出 |
|---|---|---|---|---|---|
| 1 | 1 | `def fact(n):` | 全局 | — |  |
| 2 | 6 | `print(fact(3))` | 全局 | 调用 fact(n=3) |  |
| 3 | 2 | `if n <= 1:` |   fact(n=3) | — |  |
| 4 | 4 | `rest = fact(n - 1)` |   fact(n=3) | 调用 fact(n=2) |  |
| 5 | 2 | `if n <= 1:` |     fact(n=2) | — |  |
| 6 | 4 | `rest = fact(n - 1)` |     fact(n=2) | 调用 fact(n=1) |  |
| 7 | 2 | `if n <= 1:` |       fact(n=1) | — |  |
| 8 | 3 | `return 1` |       fact(n=1) | 返回 1 |  |
| 9 | 4 | `rest = fact(n - 1)（续）` |     fact(n=2) | rest=1 |  |
| 10 | 5 | `return n * rest` |     fact(n=2) | 返回 2 |  |
| 11 | 4 | `rest = fact(n - 1)（续）` |   fact(n=3) | rest=2 |  |
| 12 | 5 | `return n * rest` |   fact(n=3) | 返回 6 |  |
| 13 | 6 | `print(fact(3))（续）` | 全局 | — | 6 |
