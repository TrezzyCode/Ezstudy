# 快速上手路径 · 操作系统 · CPU 调度（第 5 章）

| 步骤 | 内容 | 需要先学 | 做法 |
|---|---|---|---|
| 1 | 周转时间 p.2 | — | 看懂到能用为止，跑通一个最小例子 |
| 2 | 等待时间 p.2 | 周转时间 | 看懂到能用为止，跑通一个最小例子 |
| 3 | FCFS 先来先服务 p.3 | — | 看懂到能用为止，跑通一个最小例子 |
| 4 | SJF 最短作业优先 p.4 | 等待时间 | 看懂到能用为止，跑通一个最小例子 |
| 5 | **平均等待时间手算（FCFS vs SJF）**（目标） p.5 | 等待时间、FCFS 先来先服务、SJF 最短作业优先 | 看懂到能用为止，跑通一个最小例子 |

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#eef5fc', 'primaryBorderColor': '#0b6bcb', 'primaryTextColor': '#1f1e1c', 'lineColor': '#a39e98', 'taskBkgColor': '#eef5fc', 'taskBorderColor': '#0b6bcb', 'taskTextColor': '#0d2a4a', 'taskTextOutsideColor': '#1f1e1c', 'sectionBkgColor': '#f6f5f4', 'altSectionBkgColor': '#ffffff', 'sectionBkgColor2': '#f6f5f4', 'gridColor': '#e5e2de', 'todayLineColor': '#b54708'}}}%%
flowchart LR
  s1["1. 周转时间"]
  s2["2. 等待时间"]
  s3["3. FCFS 先来先服务"]
  s4["4. SJF 最短作业优先"]
  s5["5. 平均等待时间手算（FCFS vs SJF）"]
  s1 --> s2
  s2 --> s4
  s2 --> s5
  s3 --> s5
  s4 --> s5
```
