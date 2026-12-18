# 传输层 · TCP 快速上手

**诊断**：下周要用 socket 写一个文件传输小程序，目标是「能用」而不是考试，所以走**快速上手**路线：从你的目标倒推，只学用得上的部分，每一步配一个能跑的最小例子。想换成临考或长期路线随时说。

**读取情况**：`net-tcp-notes.md` 共 2 页，都读到了。`p.N` 指这份笔记的页码；笔记里没有的内容标「补充·待核实」。

## 学习路径（总览）

![快速上手路径](visuals/quick-path.png)

| 步骤 | 内容 | 为什么你需要它 |
|---|---|---|
| 1 | 流量控制（rwnd） p.2 | 接收方处理不过来时，发送会被「卡住」，这是正常现象 |
| 2 | 拥塞控制（cwnd） p.2 | 刚连上时传得慢、之后变快，原因在这里 |
| 3 | 三次握手 p.1 | `connect()` / `accept()` 返回之前发生了什么 |
| 4 | 四次挥手 p.1 | `close()` / `shutdown()` 各发了什么 |
| 5 | **TIME_WAIT 与 2MSL**（目标） p.1 | 程序重启时可能遇到「地址已被占用」 |
| 6 | **发送窗口 = min(rwnd, cwnd)**（目标） p.2 | 一次能发多少，由两边中更小的那个决定 |

## 术语表

| 术语 | 一句话 | 来源 |
|---|---|---|
| SYN / ACK / FIN | 建立连接 / 确认收到 / 我这边发完了 | p.1 |
| rwnd | 接收窗口：接收方还能收多少 | p.2 |
| cwnd | 拥塞窗口：发送方估计网络能承受多少 | p.2 |
| MSS | 一个报文段最多带的数据量；cwnd 以它为单位 | p.2 |
| RTT | 一个来回的时间；慢启动每个 RTT 翻倍 | p.2 |
| ssthresh | 慢启动阈值：超过它就改成每 RTT 只加 1 MSS | p.2 |
| 2MSL | 报文在网络中最长存活时间的两倍；TIME_WAIT 要等这么久 | p.1；MSL 的定义为补充·待核实 |

## 一张图看完连接的一生

![TCP 连接的建立、传输与关闭](visuals/tcp-lifecycle.png)

握手和挥手的过程图期中一定会考，要能画出来并标出状态（p.1 老师原话）。即使你现在只是为了写程序，也值得会画。

## 第 3–5 步：在代码里看到握手、挥手和 TIME_WAIT

### 例子 · demo_tcp.py

最小例子 [`demo_tcp.py`](demo_tcp.py)，只在本机 127.0.0.1 上运行，实际跑过，输出：

```text
client: connected
server: got 5000 bytes, client closed its side
client: reply = bye
done: the client closed first, so it is the side that waits in TIME_WAIT
```

### 对照代码看 · p.1

- `socket.create_connection()` 返回、`accept()` 返回，都发生在**三次握手完成之后**（p.1）。
- `shutdown(SHUT_WR)` 发出 FIN，表示「我这边发完了」；服务器的 `recv()` 随后返回空字节（p.1 四次挥手）。
- 先发 FIN 的一方是主动关闭方，最后进入 TIME_WAIT，等 2MSL（p.1）。
- 服务器设置了 `SO_REUSEADDR`：没有它，服务器刚关就重启，可能报「Address already in use」。这一条是**补充·待核实**（笔记没讲），可以查你用的语言的 socket 文档确认。

### 自测

- 如果改成服务器先调用 `close()`，哪一方会进入 TIME_WAIT？

## 第 1、2、6 步：一次能发多少

![流量控制 vs 拥塞控制](visuals/compare.png)

可打印版见 `visuals/compare.html`。

### 发送窗口 · p.2

- 要记住的只有一句：**发送窗口 = min(rwnd, cwnd)**（p.2）。
- rwnd 小：接收方处理慢，发送方再快也发不出去。
- cwnd 小：刚连上（慢启动从 1 个 MSS 开始，p.2）或者刚遇到超时，网络还没「热起来」。

### 易错

- 流量控制和拥塞控制经常被混为一谈（p.2）。
- 区分方法是问「为了谁」：为了接收方是流量控制，为了网络是拥塞控制。

### 自测

- rwnd = 8 MSS、cwnd = 4 MSS 时，发送方一次最多能发多少？

<details>
<summary>自测答案</summary>

- 服务器先 `close()`，服务器就是主动关闭方，进入 TIME_WAIT 的是服务器（p.1）。
- min(8, 4) = 4 MSS（p.2）。

</details>

## 先不用学的

为什么握手要三次（p.1）和慢启动的细节（p.2）对写程序不是必需的。期末常考画 cwnd 随 RTT 变化的图（p.2），到复习时再学。
