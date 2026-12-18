**Diagnosis**: the final is in 3 weeks, you have about 1.5 hours a day, and you want real understanding, so I recommend the **long-term route**. Weeks 1 and 2 follow the order of your slides (sorting, then graphs); week 3 is for catching up and a full practice exam. You can switch to a shorter route at any time and keep everything below.

**Reading**: all 15 pages were read. Your slides say outright what is examined on p.3, p.5, p.6, p.10 and p.12; everything else I mark as *inferred*.

## Knowledge map

```mermaid
flowchart LR
  subgraph n_c1["Sorting"]
    subgraph n_t1["How sorts are compared"]
      direction TB
      n_p1["Time, extra space, stability · p.2"]
      class n_p1 low
      n_p2["What a stable sort is · supplement · verify"]
      class n_p2 supp
    end
    class n_t1 group
    subgraph n_t2["Sorting algorithms"]
      direction TB
      n_p3["Insertion sort · p.3"]
      class n_p3 high
      n_p4["Merge sort · p.4"]
      class n_p4 medium
      n_p5["Quicksort (Lomuto partition) · p.5"]
      class n_p5 high
      n_p6["Sorting comparison table · p.6"]
      class n_p6 high
      n_p7["Ω(n log n) lower bound · p.7"]
      class n_p7 medium
    end
    class n_t2 group
  end
  class n_c1 chapter
  subgraph n_c2["Graphs"]
    subgraph n_t3["Representing graphs"]
      direction TB
      n_p8["Adjacency matrix vs list · p.8"]
      class n_p8 medium
    end
    class n_t3 group
    subgraph n_t4["Traversal"]
      direction TB
      n_p9["BFS · p.9"]
      class n_p9 high
      n_p10["DFS · p.10"]
      class n_p10 high
      n_p11["Topological sort · p.11"]
      class n_p11 medium
    end
    class n_t4 group
    subgraph n_t5["Shortest paths"]
      direction TB
      n_p12["Dijkstra's algorithm · p.12,13"]
      class n_p12 high
      n_p13["Common mistakes · p.14"]
      class n_p13 medium
    end
    class n_t5 group
  end
  class n_c2 chapter
  n_p1 --> n_p2
  n_p1 --> n_p3
  n_p1 --> n_p4
  n_p1 --> n_p5
  n_p2 --> n_p6
  n_p3 --> n_p6
  n_p4 --> n_p6
  n_p5 --> n_p6
  n_p6 --> n_p7
  n_p8 --> n_p9
  n_p8 --> n_p10
  n_p10 --> n_p11
  n_p9 --> n_p12
  n_p5 --> n_p13
  n_p9 --> n_p13
  n_p12 --> n_p13
  classDef high fill:#fdf1e7,stroke:#b54708,color:#3d2408,stroke-width:1.5px
  classDef medium fill:#eef5fc,stroke:#0b6bcb,color:#0d2a4a
  classDef low fill:#f6f5f4,stroke:#a39e98,color:#3d3a37
  classDef supp fill:#fff6dc,stroke:#8a5a00,color:#3d2b00,stroke-dasharray:4 3
  classDef group fill:#fbfaf9,stroke:#d6d3cf,color:#615d59
  classDef chapter fill:#ffffff,stroke:#a39e98,color:#1f1e1c
```
Orange = high priority, blue = medium, grey = low, dashed = supplement; arrows = learn first. The interactive version is in `knowledge-map.html`.

## Three-week plan

| Week | What | Self-test | Review days (self-test, not rereading) |
|---|---|---|---|
| 1 | How sorts are compared, stability, insertion, merge, quicksort (Lomuto), the comparison table, the Ω(n log n) bound | trace, compare, short answer | 12-26, 12-29, 01-01, 01-04 |
| 2 | Adjacency matrix vs list, BFS, DFS, topological sort, Dijkstra, common mistakes | trace, hand calculation | 01-02, 01-04, 01-06 |
| 3 | Buffer: weak spots and a timed practice exam | full mock | 01-08 final review |

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#eef5fc', 'primaryBorderColor': '#0b6bcb', 'primaryTextColor': '#1f1e1c', 'lineColor': '#a39e98', 'taskBkgColor': '#eef5fc', 'taskBorderColor': '#0b6bcb', 'taskTextColor': '#0d2a4a', 'taskTextOutsideColor': '#1f1e1c', 'sectionBkgColor': '#f6f5f4', 'altSectionBkgColor': '#ffffff', 'sectionBkgColor2': '#f6f5f4', 'gridColor': '#e5e2de', 'todayLineColor': '#b54708'}}}%%
gantt
  title Long-term plan
  dateFormat YYYY-MM-DD
  axisFormat %m-%d
  section Stage
  Week 1 :t0, 2026-12-19, 7d
  Week 2 :t1, 2026-12-26, 7d
  Slack week (gaps, mock papers) :t2, 2027-01-02, 7d
  section Reviews
  Week 1 ↺ :t3, 2026-12-26, 1d
  Week 1 ↺ :t4, 2026-12-29, 1d
  Week 1 ↺ :t5, 2027-01-01, 1d
  Week 1 ↺ :t6, 2027-01-04, 1d
  Week 2 ↺ :t7, 2027-01-02, 1d
  Week 2 ↺ :t8, 2027-01-04, 1d
  Week 2 ↺ :t9, 2027-01-06, 1d
```

Review gaps grow but each stays within about 20% of the time left before the exam, which is where spacing helps most (Cepeda et al., 2008).

## Week 1 in detail: sorting (p.2–p.7)

**Goal by Sunday**: trace insertion sort and one quicksort partition by hand, and fill in the comparison table (p.6) from memory.

| Day | Understand (45 min) | Practise (45 min) |
|---|---|---|
| 1 | Time, space, stability (p.2). What "stable" means: equal keys keep their order (Supplement · verify; the slides use the word without defining it) | Sort (3,a) (1,b) (3,c) and check whether a and c keep their order |
| 2 | Insertion sort (p.3): why the sorted prefix grows by one each pass | Trace 5, 2, 4, 6, 1, 3; write the array after each pass |
| 3 | Merge sort (p.4): where T(n) = 2T(n/2) + O(n) comes from | Draw the recursion tree for n = 8 and count the work per level |
| 4 | Quicksort with **Lomuto** partition (p.5): the last element is the pivot | Partition 5, 3, 8, 4, 2 by hand, then check with the step page |
| 5 | The comparison table (p.6, "examined every year") and the lower bound (p.7) | Fill the table from memory; explain why no comparison sort beats n log n |
| 6–7 | Buffer | Weekend self-test |

**Explain it to yourself first** (do not look anything up):
- Why is insertion sort O(n) on already-sorted input but O(n^2) on reversed input?
- Why does a last-element pivot make quicksort O(n^2) on sorted input (p.5)?

### Weekend self-test

1. **Trace**: insertion sort on 5, 2, 4, 6, 1, 3. Write the array after each outer pass.
2. **Trace**: one Lomuto partition of 5, 3, 8, 4, 2. Where does the pivot end up?
3. **Compare**: fill in best/average/worst time, stable?, extra space for insertion, merge and quick (p.6).
4. **Short answer**: in one sentence, why is quicksort not stable?

<details><summary>Answers</summary>

1. 2 5 4 6 1 3 → 2 4 5 6 1 3 → 2 4 5 6 1 3 → 1 2 4 5 6 3 → 1 2 3 4 5 6 (from `algo_steps.py insertion`, attached as `insertion-steps.md`).
2. Pivot 2; no element is ≤ 2, so i stays at 0 and the pivot swaps into index 0: 2 3 8 4 5.
3. Insertion O(n) / O(n^2) / O(n^2), stable, O(1). Merge O(n log n) in all three, stable, O(n). Quick O(n log n) / O(n log n) / O(n^2), not stable, in-place (p.3–p.6).
4. Partition swaps elements over long distances, so equal keys can change order (Supplement · verify; p.5 only states "not stable").

</details>

### Flashcards for the review days

| Front | Back | Page |
|---|---|---|
| Insertion sort: best and worst case | O(n) on sorted input, O(n^2) | p.3 |
| Merge sort recurrence | T(n) = 2T(n/2) + O(n) = O(n log n) | p.4 |
| Pivot in this course | last element (Lomuto) | p.5 |
| Which of the three sorts are stable? | insertion and merge | p.3, p.4, p.5 |
| Lower bound for comparison sorts | Ω(n log n) | p.7 |

On review days, mix these cards with later weeks' cards; cards you miss come back next time.

---
Priorities are inferred from your slides; your instructor's word wins. If you have past papers, send them and I'll re-rank.

Tell me when week 2 starts and I'll expand it. Want this as a **PDF** or **Word** file?
