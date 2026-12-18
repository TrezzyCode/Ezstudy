# 临考时间块 · 操作系统 · CPU 调度（第 5 章）

> 这是按材料信号排出的计划，不保证押中考点；时间不够时先砍低优先级，不要每块都只做一半。

| 时间块 | 时间 | 内容 | 做法 |
|---|---|---|---|
| 时间块 1 | 12-18 20:00–20:30 | 周转时间 p.2；等待时间 p.2 | 看一句话记法 → 遮住回忆 → 做 2–3 道题 |
| 时间块 2 | 12-18 20:40–21:22 | SJF 最短作业优先 p.4；平均等待时间手算（FCFS vs SJF） p.5 | 先看例题再独立做一遍，记下易错点；交错回顾：混合前面各块的题；先扫一眼前置：FCFS 先来先服务 p.3 |
| 时间块 3 | 12-18 21:32–21:53 | 调度算法对比 p.9 | 看一句话记法 → 遮住回忆 → 做 2–3 道题；先扫一眼前置：FCFS 先来先服务 p.3、RR 时间片轮转 p.6、优先级调度与老化 p.7 |
| 限时模拟测试 | 12-18 22:03–22:30 | — | 按题型限时做题，对答案、评分点、错因 |
| 最后复盘 | 12-18 22:30–22:48 | — | 只看速记表和错题，不再学新内容 |

机动时间: 18 min

**时间富余再看**：响应时间与吞吐量
**这次放弃（低优先级或时间不够）**：甘特图画法

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#eef5fc', 'primaryBorderColor': '#0b6bcb', 'primaryTextColor': '#1f1e1c', 'lineColor': '#a39e98', 'taskBkgColor': '#eef5fc', 'taskBorderColor': '#0b6bcb', 'taskTextColor': '#0d2a4a', 'taskTextOutsideColor': '#1f1e1c', 'sectionBkgColor': '#f6f5f4', 'altSectionBkgColor': '#ffffff', 'sectionBkgColor2': '#f6f5f4', 'gridColor': '#e5e2de', 'todayLineColor': '#b54708'}}}%%
gantt
  title 临考时间块
  dateFormat YYYY-MM-DD HH:mm
  axisFormat %m-%d %H:%M
  section 学习并自测
  时间块 1 :t0, 2026-12-18 20:00, 30m
  时间块 2 :t1, 2026-12-18 20:40, 42m
  时间块 3 :t2, 2026-12-18 21:32, 21m
  section 限时模拟测试
  限时模拟测试 :t3, 2026-12-18 22:03, 27m
  section 最后复盘
  最后复盘 :t4, 2026-12-18 22:30, 18m
```
