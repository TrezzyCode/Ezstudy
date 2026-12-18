# Extracted course material

## [s1] net-tcp-notes.md (2 pages, read with stdlib)

### s1 p.1: # 计算机网络 · 传输层笔记（第 3 章）
> Priority hint: high (exam words: 会考, 期中)
本笔记为 EzStudy 项目自编，用于测试。
## TCP 连接管理
- 三次握手：客户端发 SYN（seq=x）；服务器回 SYN+ACK（seq=y, ack=x+1）；客户端回 ACK（ack=y+1）
- 为什么要三次：防止已经失效的连接请求突然又传到服务器，导致错误建立连接
- 四次挥手：双方各自发送 FIN 并收到对方的 ACK
- 主动关闭方最后进入 TIME_WAIT，等待 2MSL 再关闭
- 老师说：握手和挥手的过程图期中一定会考，要能画出来并标出状态

### s1 p.2: ## 流量控制与拥塞控制
> Priority hint: high (exam words: 常考, 易错, 期末)
- 流量控制：接收方用接收窗口 rwnd 告诉发送方自己还能收多少，防止发送方把接收方淹没
- 拥塞控制：发送方用拥塞窗口 cwnd 限制发送速率，防止把网络淹没
- 发送窗口 = min(rwnd, cwnd)
- 慢启动：cwnd 从 1 个 MSS 开始，每经过一个 RTT 翻倍，直到达到阈值 ssthresh
- 拥塞避免：超过 ssthresh 后，每个 RTT 只加 1 个 MSS
- 超时：ssthresh = cwnd / 2，cwnd 重置为 1，重新慢启动
- 收到 3 个重复 ACK（Reno）：ssthresh = cwnd / 2，cwnd 减半后进入拥塞避免（快速恢复）
- 易错：流量控制和拥塞控制经常被混为一谈；期末常考画 cwnd 随 RTT 变化的图

