**Route**: exam in 3 hours, and you asked for two specific traces, so this is the **exam cram** route: just the two traces, no lecture. Both tables below come from running the algorithms with `algo_steps.py`, not from hand-tracing.

## 1. Quicksort: one partition of 5, 3, 8, 4, 2

Your slides use **Lomuto partition with the last element as the pivot** (p.5), so that is what I traced. (Hoare partition would give different middle steps.)

| Step | Array | What happens |
|---|---|---|
| 0 | 5 3 8 4 2 | Partition the whole range [0, 4]; pivot = last element a[4] = 2 |
| 1 | _5_ 3 8 4 2 | 5 > 2, stays on the right |
| 2 | 5 _3_ 8 4 2 | 3 > 2, stays on the right |
| 3 | 5 3 _8_ 4 2 | 8 > 2, stays on the right |
| 4 | 5 3 8 _4_ 2 | 4 > 2, stays on the right |
| 5 | **2** 3 8 4 **5** | No element was ≤ 2, so the left part is empty: swap the pivot into index 0 |

Result of this partition: **2 | 3 8 4 5**. The pivot 2 is in its final position (index 0); quicksort then recurses on [1, 4] only. This is also the worst-case shape mentioned on p.5: the pivot was the minimum, so one side is empty.

Exam habit for "trace one partition step" (p.5): write the pivot, mark each comparison, and show the array after the final pivot swap.

The full sort (all three partitions) is in the attached `quick-steps.md`; the interactive version with prev / next is `quick-steps.html`.

## 2. Dijkstra on the slide example (p.13)

Graph from p.13: A-B 4, A-C 1, C-B 2, B-D 1, C-D 5, D-E 3 (undirected), source A.

| Step | Settle | Visited | A | B | C | D | E | Note |
|---|---|---|---|---|---|---|---|---|
| 0 | — | — | 0 | ∞ | ∞ | ∞ | ∞ | Start at A |
| 1 | A (0) | A | 0 | 4 | 1 | ∞ | ∞ | Relax A→B (4), A→C (1) |
| 2 | C (1) | A C | 0 | **3** | 1 | 6 | ∞ | Relax C→B: 4 → 3; C→D: ∞ → 6 |
| 3 | B (3) | A C B | 0 | 3 | 1 | **4** | ∞ | Relax B→D: 6 → 4 |
| 4 | D (4) | A C B D | 0 | 3 | 1 | 4 | 7 | Relax D→E: ∞ → 7 |
| 5 | E (7) | A C B D E | 0 | 3 | 1 | 4 | 7 | Done |

Final distances: **A 0, C 1, B 3, D 4, E 7**, settled in the order A, C, B, D, E. This matches the settle order on p.13.

The two updates to watch (bold above) are where students lose marks: B improves from 4 to 3 via C, and D improves from 6 to 4 via B. The final exam asks for exactly this distance table (p.12). The step-by-step table (relaxations on separate rows) is in `dijkstra-steps.md` / `dijkstra-steps.html`.

## Quick self-check (2 minutes)

Cover the tables and redo both on paper, then compare. If the partition is solid, try a Lomuto partition of 4, 7, 1, 6, 3 on your own.

---

Want these exported as **PDF** or **Word** for printing? Reply "PDF", "Word" or "both".
