This looks like a live quiz in progress (timer, "Question 2 of 5", Submit), so I won't give the answer, but here is the method on different numbers.

**What it tests**: average waiting time under **non-preemptive SJF** when processes arrive at different times.

**Same method, different numbers**: P1 (0, 3), P2 (1, 5), P3 (2, 1).

1. At time 0 only P1 has arrived, so P1 runs 0–3 (non-preemptive: it is not interrupted).
2. At time 3, P2 and P3 are both waiting. Pick the shortest burst: P3 runs 3–4, then P2 runs 4–9.
3. Waiting time = start time − arrival time: P1 = 0 − 0 = 0, P3 = 3 − 2 = 1, P2 = 4 − 1 = 3.
4. Average = (0 + 1 + 3) / 3 = 4/3 ≈ 1.33.

Gantt chart: `| P1 0–3 | P3 3–4 | P2 4–9 |`

**Pitfall**: SJF chooses only among processes that have *already arrived*. Don't sort all processes by burst time at the start.

**Hint for your first step**: look at who has arrived at time 0, and remember that once a process starts it runs to the end.

Send me your answer and working after the quiz closes and I'll check it step by step.
