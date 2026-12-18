# 示例输出 · 快速上手路线

> 场景：学生说「下周的操作系统实验要写一个调度模拟器，算 FCFS 和 SJF 的平均等待时间，我只想尽快能用」。
> 路径由 `study_plan.py quick --targets p8` 生成（[quick-plan.md](quick-plan.md)），讲解和示例代码由模型撰写，代码已经实际运行过。

---

**诊断**：实验在几天后，目标是「能用」，所以推荐**快速上手**路线。只学实验用得到的 5 个知识点，其余内容（RR、优先级调度）等考前再说。

## 学习路径

```mermaid
flowchart LR
  s1["1. 周转时间"] --> s2["2. 等待时间"]
  s2 --> s3["3. SJF"]
  s2 --> s5["5. 平均等待时间手算"]
  s3 --> s5
  s4["4. FCFS"] --> s5
```

| 步骤 | 学什么 | 学到什么程度就够 |
|---|---|---|
| 1 | 周转时间 p.2 | 会用公式「完成 − 到达」 |
| 2 | 等待时间 p.2 | 会用公式「周转 − 运行」 |
| 3 | SJF p.4 | 知道「只能从已经到达的进程里挑最短的」 |
| 4 | FCFS p.3 | 知道「按到达顺序、不抢占」 |
| 5 | 平均等待时间手算 p.5 | 能对着 p.5 的例题手算出 17 和 3 |

## 先做这个：跑通一个最小例子

先手算 p.5 的例题，再用下面这段代码验证。实验要写的就是它的扩展版。

```python
def waiting_times(procs, policy):
    """procs: [(name, arrival, burst)]; policy: 'fcfs' or 'sjf' (non-preemptive)."""
    t, waits, left = 0, {}, sorted(procs, key=lambda p: p[1])
    while left:
        ready = [p for p in left if p[1] <= t] or [left[0]]   # CPU idle: jump to next arrival
        pick = ready[0] if policy == "fcfs" else min(ready, key=lambda p: (p[2], p[1]))
        name, arrival, burst = pick
        t = max(t, arrival)
        waits[name] = t - arrival          # waiting = start - arrival (no preemption)
        t += burst
        left.remove(pick)
    return waits

procs = [("P1", 0, 24), ("P2", 0, 3), ("P3", 0, 3)]
for policy in ("fcfs", "sjf"):
    w = waiting_times(procs, policy)
    print(policy, w, sum(w.values()) / len(w))
# fcfs {'P1': 0, 'P2': 24, 'P3': 27} 17.0
# sjf {'P2': 0, 'P3': 3, 'P1': 6} 3.0
```

## 再做这个

1. 换一组不同到达时间的数据：P1(0,8)、P2(1,4)、P3(2,9)、P4(3,5)。答案应该是 FCFS 8.75、SJF 7.75。
2. 加一列周转时间：周转 = 等待 + 运行。
3. 如果实验还要求做 RR，再回来看 p.6。

## 常见坑

- 非抢占 SJF 挑了还没到达的进程。上面代码里的 `ready` 就是在防这个错。
- CPU 空闲时忘了把时间往前跳。
- 把「等待 = 开始 − 到达」用在了抢占式算法上。这个公式只适用于非抢占算法，抢占式要用「周转 − 运行」。

## 术语表

| 术语 | 意思 | 页 |
|---|---|---|
| 周转时间 | 完成 − 到达 | p.2 |
| 等待时间 | 在就绪队列里排队的总时间，等于周转 − 运行 | p.2 |
| 非抢占 | 进程一旦开始运行就一直跑到结束 | p.3 |
| 护航效应 | 短进程排在长进程后面，被迫长时间等待 | p.3 |
| SRTF | SJF 的抢占版 | p.4 |
