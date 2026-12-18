**诊断**：三天后期中考、每天 2 小时、目标是拿分，走**临考**路线，分 3 天学：前两天学新内容，第三天做限时模拟和复盘。

**读取情况**：2 页笔记都读到了。p.1 写明「握手和挥手的过程图期中一定会考」，这两项按「材料明确」处理；其他重点是推断的。

## 知识地图

```mermaid
flowchart LR
  subgraph n_t1["连接管理"]
    direction TB
    n_n1["三次握手 · p.1"]
    class n_n1 high
    n_n2["为什么要三次握手 · p.1"]
    class n_n2 medium
    n_n3["四次挥手 · p.1"]
    class n_n3 high
    n_n4["TIME_WAIT 与 2MSL · p.1"]
    class n_n4 medium
  end
  class n_t1 group
  subgraph n_t2["流量控制与拥塞控制"]
    direction TB
    n_n5["流量控制（rwnd） · p.2"]
    class n_n5 high
    n_n6["拥塞控制（cwnd） · p.2"]
    class n_n6 high
    n_n7["发送窗口 = min(rwnd, cwnd) · p.2"]
    class n_n7 medium
    n_n8["慢启动与拥塞避免 · p.2"]
    class n_n8 high
    n_n9["超时与 3 个重复 ACK · p.2"]
    class n_n9 high
    n_n10["流量控制 vs 拥塞控制 · p.2"]
    class n_n10 high
  end
  class n_t2 group
  n_n1 --> n_n2
  n_n1 --> n_n3
  n_n3 --> n_n4
  n_n5 --> n_n7
  n_n6 --> n_n7
  n_n6 --> n_n8
  n_n8 --> n_n9
  n_n5 --> n_n10
  n_n6 --> n_n10
  classDef high fill:#fdf1e7,stroke:#b54708,color:#3d2408,stroke-width:1.5px
  classDef medium fill:#eef5fc,stroke:#0b6bcb,color:#0d2a4a
  classDef low fill:#f6f5f4,stroke:#a39e98,color:#3d3a37
  classDef supp fill:#fff6dc,stroke:#8a5a00,color:#3d2b00,stroke-dasharray:4 3
  classDef group fill:#fbfaf9,stroke:#d6d3cf,color:#615d59
  classDef chapter fill:#ffffff,stroke:#a39e98,color:#1f1e1c
```
橙色 = 高优先级，蓝色 = 中；箭头 = 先学。

## 三天计划

| 时间块 | 时间 | 内容 |
|---|---|---|
| 1 | 12-19 19:00–19:42 | 流量控制 rwnd、拥塞控制 cwnd（p.2） |
| 2 | 12-19 19:52–20:13 | 两者对比（p.2） |
| 3 | 12-19 20:23–20:53 | 三次握手（p.1） |
| 4 | 12-20 19:00–19:30 | 四次挥手（p.1） |
| 5 | 12-20 19:40–20:10 | 慢启动与拥塞避免（p.2） |
| 6 | 12-20 20:20–20:59 | 超时与 3 个重复 ACK（p.2） |
| 模拟 | 12-21 19:00–19:54 | 下面的自测题，限时 |
| 复盘 | 12-21 19:54–20:30 | 只看图和错题 |

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#eef5fc', 'primaryBorderColor': '#0b6bcb', 'primaryTextColor': '#1f1e1c', 'lineColor': '#a39e98', 'taskBkgColor': '#eef5fc', 'taskBorderColor': '#0b6bcb', 'taskTextColor': '#0d2a4a', 'taskTextOutsideColor': '#1f1e1c', 'sectionBkgColor': '#f6f5f4', 'altSectionBkgColor': '#ffffff', 'sectionBkgColor2': '#f6f5f4', 'gridColor': '#e5e2de', 'todayLineColor': '#b54708'}}}%%
gantt
  title 临考时间块
  dateFormat YYYY-MM-DD HH:mm
  axisFormat %m-%d %H:%M
  section 学习并自测
  时间块 1 :t0, 2026-12-19 19:00, 42m
  时间块 2 :t1, 2026-12-19 19:52, 21m
  时间块 3 :t2, 2026-12-19 20:23, 30m
  时间块 4 :t3, 2026-12-20 19:00, 30m
  时间块 5 :t4, 2026-12-20 19:40, 30m
  时间块 6 :t5, 2026-12-20 20:20, 39m
  section 限时模拟测试
  限时模拟测试 :t6, 2026-12-21 19:00, 54m
  section 最后复盘
  最后复盘 :t7, 2026-12-21 19:54, 36m
```
时间不够展开的：为什么要三次握手、TIME_WAIT 与 2MSL、发送窗口 = min(rwnd, cwnd)（都在 p.1–p.2，复盘时各看一眼）。

## 第 1 天 · 流量控制 vs 拥塞控制（p.2，笔记标了易错）

| | 流量控制 | 拥塞控制 |
|---|---|---|
| 防止什么 | 发送方把**接收方**淹没 | 发送方把**网络**淹没 |
| 用哪个窗口 | 接收窗口 rwnd，由接收方告知 | 拥塞窗口 cwnd，由发送方自己维护 |
| 一起起作用 | 发送窗口 = min(rwnd, cwnd) | |

## 第 1 天 · 三次握手（p.1，期中必考）

```mermaid
sequenceDiagram
  participant C as 客户端
  participant S as 服务器
  C->>S: SYN, seq = x
  S->>C: SYN + ACK, seq = y, ack = x + 1
  C->>S: ACK, ack = y + 1
  Note over C,S: 连接建立
```
为什么要三次（p.1）：防止已经失效的连接请求突然又传到服务器，导致错误建立连接。
状态名（客户端 SYN_SENT → ESTABLISHED，服务器 LISTEN → SYN_RCVD → ESTABLISHED）你的笔记里没有，是补充·待核实；老师要求标状态的话，按课本核对一遍。

## 第 2 天 · 四次挥手（p.1）
- 双方各自发送 FIN，并收到对方的 ACK，一共 4 个报文段。
- 主动关闭方最后进入 TIME_WAIT，等待 2MSL 再关闭。
- 画图时照着上面的握手图画：左边先发 FIN，右边回 ACK，右边再发 FIN，左边回 ACK。

## 第 2 天 · cwnd 怎么变（p.2）
规则全部来自 p.2：慢启动阶段每个 RTT 翻倍；到了 ssthresh 之后每个 RTT 加 1；超时就 ssthresh = cwnd/2、cwnd = 1；3 个重复 ACK（Reno）就 ssthresh = cwnd/2、cwnd 减半后进入拥塞避免。

例（ssthresh 初始为 8，单位 MSS）：

| RTT | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9（第 8 轮后超时） |
|---|---|---|---|---|---|---|---|---|---|
| cwnd | 1 | 2 | 4 | 8 | 9 | 10 | 11 | 12 | 1，ssthresh = 6 |

如果第 8 轮之后收到的是 3 个重复 ACK，而不是超时：ssthresh = 6，cwnd = 6，之后每个 RTT 加 1。

## 第 3 天 · 限时自测（40 分钟）
1. 画出三次握手，标出每个报文段的 seq / ack。
2. 用一句话分别说明流量控制和拥塞控制防止的是什么。
3. ssthresh = 16，cwnd 从 1 开始，第 6 个 RTT 时 cwnd 是多少？如果此时超时，接下来 ssthresh 和 cwnd 是多少？

<details><summary>答案</summary>

1. 见上图。
2. 流量控制防止发送方把接收方淹没；拥塞控制防止发送方把网络淹没（p.2）。
3. cwnd 依次为 1、2、4、8、16、17，第 6 个 RTT 是 17；超时后 ssthresh = 8（17/2 取整，按你们课本的取整约定核对），cwnd = 1。

</details>

---
重点是按笔记推断的，最终以老师的要求为准。

要把这份复习笔记导出成 **PDF** 或 **Word** 吗？
