**诊断**：明早考试、今晚 3 小时、目标是拿分，所以走**临考极速**路线：只学高优先级，最后留出限时自测和复盘。想换成快速上手或长期路线随时说，知识点不用重做。

**读取情况**：9 页里第 8 页（p.8）没有文字，只有一张图。我把它存成图片看过了，是一个示意框，没有新知识点。

## 知识地图

```mermaid
flowchart LR
  subgraph n_t1["调度准则"]
    direction TB
    n_p1["周转时间 · p.2"]
    class n_p1 high
    n_p2["等待时间 · p.2"]
    class n_p2 high
    n_p3["响应时间与吞吐量 · p.2"]
    class n_p3 low
  end
  class n_t1 group
  subgraph n_t2["调度算法"]
    direction TB
    n_p4["FCFS 先来先服务 · p.3"]
    class n_p4 medium
    n_p5["SJF 最短作业优先 · p.4"]
    class n_p5 high
    n_p6["RR 时间片轮转 · p.6"]
    class n_p6 medium
    n_p7["优先级调度与老化 · p.7"]
    class n_p7 medium
  end
  class n_t2 group
  subgraph n_t3["手算与比较"]
    direction TB
    n_p8["平均等待时间手算（FCFS vs SJF） · p.5"]
    class n_p8 high
    n_p9["调度算法对比 · p.9"]
    class n_p9 high
    n_p10["甘特图画法 · 补充·待核实"]
    class n_p10 supp
  end
  class n_t3 group
  n_p1 --> n_p2
  n_p2 --> n_p5
  n_p4 --> n_p6
  n_p2 --> n_p8
  n_p4 --> n_p8
  n_p5 --> n_p8
  n_p4 --> n_p9
  n_p5 --> n_p9
  n_p6 --> n_p9
  n_p7 --> n_p9
  n_p8 --> n_p10
  classDef high fill:#fdf1e7,stroke:#b54708,color:#3d2408,stroke-width:1.5px
  classDef medium fill:#eef5fc,stroke:#0b6bcb,color:#0d2a4a
  classDef low fill:#f6f5f4,stroke:#a39e98,color:#3d3a37
  classDef supp fill:#fff6dc,stroke:#8a5a00,color:#3d2b00,stroke-dasharray:4 3
  classDef group fill:#fbfaf9,stroke:#d6d3cf,color:#615d59
  classDef chapter fill:#ffffff,stroke:#a39e98,color:#1f1e1c
```
橙色 = 高优先级，蓝色 = 中，灰色 = 低，虚线框 = 补充；箭头 = 先学。可交互版见附件 `knowledge-map.html`。

## 今晚的时间块

| 时间块 | 时间 | 内容 | 做法 |
|---|---|---|---|
| 1 | 20:00–20:30 | 周转时间、等待时间 p.2 | 记公式 → 遮住默写 → 做 2 道题 |
| 2 | 20:40–21:22 | SJF p.4；平均等待时间手算 p.5 | 先扫一眼 FCFS p.3，再独立重做 p.5 例题 |
| 3 | 21:32–21:53 | 调度算法对比 p.9 | 先扫一眼 FCFS p.3、RR p.6、优先级 p.7 |
| 自测 | 22:03–22:30 | 下面 3 道题，限时 25 分钟 | 做完对答案 |
| 复盘 | 22:30–22:48 | 只看错题和公式 | 不再学新内容 |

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

这次不展开：甘特图画法（补充·待核实，课件里没有，手算时顺手画即可）；响应时间与吞吐量（只出现一次）。

## 时间块 1 · 公式（p.2，备注写明「考试重点」）
- **周转 = 完成 − 到达**；**等待 = 周转 − 运行**
- 易错：进程不是 0 时刻到达时，忘了减去自己的到达时间。

## 时间块 2 · SJF 与手算（p.4–p.5，p.5 备注「每年都考」）
- SJF：挑下一个 CPU 区间最短的；**所有进程同时到达**时平均等待时间最优（p.4 备注）。
- 前置一句话：FCFS 按到达顺序、不抢占（p.3）。
- p.5 例题：P1=24, P2=3, P3=3 同时到达。FCFS 平均等待 (0+24+27)/3 = 17；SJF (6+0+3)/3 = 3。
- 易错：非抢占 SJF 只能在**已经到达**的进程里挑。

## 时间块 3 · 算法对比（p.9，备注「期末会考」）

| | FCFS p.3 | SJF p.4 | RR p.6 | 优先级 p.7 |
|---|---|---|---|---|
| 抢占 | 否 | 否（抢占版 SRTF） | 是 | 看实现 |
| 优点 | 简单 | 平均等待最优 | 适合分时系统 | 紧急任务先跑 |
| 问题 | 护航效应 | 区间长度只能预测 | q 太大变 FCFS，太小切换开销大 | 饥饿，用老化解决 |

「优先级 · 抢占」一格是补充·待核实，课件没写。

## 限时自测（25 分钟）
1. P1=6、P2=8、P3=2，都在 0 时刻到达，分别算 FCFS 和 SJF 的平均等待时间。
2. 为什么 p.4 说 SJF「最优」要加「同时到达」这个前提？
3. 用两句话比较 FCFS 和 RR 的主要问题。

<details><summary>答案</summary>

1. FCFS：等待 0、6、14，平均 20/3 ≈ 6.67。SJF（P3, P1, P2）：等待 2、8、0，平均 10/3 ≈ 3.33。
2. 进程不是同时到达时，后到的短作业要等正在跑的长作业做完，非抢占 SJF 就不一定最优。
3. FCFS 有护航效应，短进程被长进程拖住；RR 的问题在时间片 q：太大退化成 FCFS，太小切换开销大。

</details>

---
重点是按课件里的信号推断的，最终以老师的要求为准。有往年题的话发给我，排序会更准。

要把这份笔记导出成 **PDF** 或 **Word** 吗？
