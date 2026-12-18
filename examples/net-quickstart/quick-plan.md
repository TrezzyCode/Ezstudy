# 快速上手路径 · 计算机网络 · 传输层（第 3 章）

| 步骤 | 内容 | 需要先学 | 做法 |
|---|---|---|---|
| 1 | 流量控制（rwnd） p.2 | — | 看懂到能用为止，跑通一个最小例子 |
| 2 | 拥塞控制（cwnd） p.2 | — | 看懂到能用为止，跑通一个最小例子 |
| 3 | 三次握手 p.1 | — | 看懂到能用为止，跑通一个最小例子 |
| 4 | 四次挥手 p.1 | 三次握手 | 看懂到能用为止，跑通一个最小例子 |
| 5 | **TIME_WAIT 与 2MSL**（目标） p.1 | 四次挥手 | 看懂到能用为止，跑通一个最小例子 |
| 6 | **发送窗口 = min(rwnd, cwnd)**（目标） p.2 | 流量控制（rwnd）、拥塞控制（cwnd） | 看懂到能用为止，跑通一个最小例子 |

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#eef5fc', 'primaryBorderColor': '#0b6bcb', 'primaryTextColor': '#1f1e1c', 'lineColor': '#a39e98', 'taskBkgColor': '#eef5fc', 'taskBorderColor': '#0b6bcb', 'taskTextColor': '#0d2a4a', 'taskTextOutsideColor': '#1f1e1c', 'sectionBkgColor': '#f6f5f4', 'altSectionBkgColor': '#ffffff', 'sectionBkgColor2': '#f6f5f4', 'gridColor': '#e5e2de', 'todayLineColor': '#b54708'}}}%%
flowchart LR
  s1["1. 流量控制（rwnd）"]
  s2["2. 拥塞控制（cwnd）"]
  s3["3. 三次握手"]
  s4["4. 四次挥手"]
  s5["5. TIME_WAIT 与 2MSL"]
  s6["6. 发送窗口 = min(rwnd, cwnd)"]
  s3 --> s4
  s4 --> s5
  s1 --> s6
  s2 --> s6
```
