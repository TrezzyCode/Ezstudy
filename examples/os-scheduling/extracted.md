# Extracted course material

## [s1] os-scheduling.pptx (9 pages, read with stdlib)

### s1 p.1: CPU 调度（第 5 章）
> Priority hint: medium (terms repeated on 3+ pages: 等待时间)
> Bold: 等待时间
操作系统 · 进程管理
本章目标：理解调度准则并会手算平均等待时间

### s1 p.2: 调度准则
> Priority hint: high (exam words: 考试, 重点; terms repeated on 3+ pages: 等待时间)
> Bold: 周转时间; 等待时间
CPU 利用率、吞吐量
周转时间 = 完成时间 − 到达时间
等待时间 = 周转时间 − 运行时间
响应时间：从提交到第一次响应
Speaker notes: 考试重点：周转时间与等待时间的公式一定要会算。

### s1 p.3: 先来先服务 FCFS
> Priority hint: medium (bold text)
> Bold: 护航效应
按到达顺序运行，非抢占
实现简单：一个 FIFO 队列
护航效应（convoy effect）：短进程排在长进程后面

### s1 p.4: 最短作业优先 SJF
> Priority hint: high (exam words: 注意; terms repeated on 3+ pages: 等待时间)
> Bold: 等待时间
选择下一个 CPU 区间最短的进程
在平均等待时间上是最优的
难点：无法提前知道下一个 CPU 区间长度，只能预测
抢占式版本称为 SRTF
Speaker notes: 注意：SJF 最优的前提是所有进程同时到达。

### s1 p.5: 例题：FCFS 与 SJF
> Priority hint: high (exam words: 都考; worked example or exercise; terms repeated on 3+ pages: 等待时间)
> Bold: SJF; 等待时间
P1=24, P2=3, P3=3，同时到达
FCFS 平均等待时间 = (0+24+27)/3 = 17
SJF 平均等待时间 = (6+0+3)/3 = 3
Speaker notes: 这类手算题每年都考。

### s1 p.6: 时间片轮转 RR
每个进程运行一个时间片 q 后回到就绪队列末尾
q 太大 → 退化为 FCFS
q 太小 → 上下文切换开销过大

### s1 p.7: 优先级调度
> Priority hint: medium (bold text)
> Bold: 老化; 饥饿
数字越小优先级越高（本课约定）
问题：饥饿（starvation）
解决：老化（aging），等待越久优先级越高

### s1 p.8: (no title)
> UNREAD: no extractable text (scanned page or blank)
> Page image for visual reading: unread-pages/s1-p8.png

### s1 p.9: 本章小结
> Priority hint: high (exam words: 会考, 期末; summary or review slide; terms repeated on 3+ pages: 等待时间)
> Bold: SJF; 护航效应; 等待时间; 老化; 饥饿
FCFS 简单但有护航效应
SJF 平均等待时间最优
RR 适合分时系统
优先级调度要用老化防止饥饿
Speaker notes: 期末会考调度算法的比较。

