# CS201 Sorting and Graphs · exam cram notes

**Route**: exam tomorrow morning, 4 hours tonight, goal is marks, so this is the **exam cram** route: only high-priority points, a timed mock test and a final review. Say so if you'd rather switch routes; the knowledge points don't need redoing.

**Reading**: all 15 pages of `dsa-sorting-graphs.pdf` had text. Citations `p.N` are pages of that PDF.

**Priorities are inferred** from the slides (exam notes, the summary slide, repetition). Your lecturer's word wins.

## Tonight's blocks

| Block | Time | Content |
|---|---|---|
| 1 | 19:00–19:32 | Insertion sort p.3; BFS p.9 |
| 2 | 19:42–20:26 | Quicksort (Lomuto) p.5; sorting comparison table p.6 |
| 3 | 20:36–20:58 | DFS p.10 |
| 4 | 21:08–21:37 | Dijkstra p.12–13 |
| Mock | 21:47–22:23 | One question of each type, timed |
| Review | 22:23–22:47 | Cheat sheet and your mistakes only |

24 minutes of buffer. Skipped tonight: common mistakes p.14 (folded into the pitfalls below), topological sort p.11, the Ω(n log n) lower bound p.7.

## Block 1 · Insertion sort and BFS

### Insertion sort · p.3

- Keywords: sorted prefix · shift right · stable · in-place
- Example: 5 2 4 6 1 3 → 1 2 3 4 5 6; the 1 shifts all the way to index 0 (`visuals/insertion.md`)
- Exam cues: "trace insertion sort", "show the array after each pass", "best case"
- Self-test: insertion-sort 3 1 2 by hand. How many shifts, and why is the best case O(n)?

### Example · trace 5 2 4 6 1 3

From `algo_steps.py`; step-through page `visuals/insertion.html`.

| After inserting | Array |
|---|---|
| 2 | 2 5 4 6 1 3 |
| 4 | 2 4 5 6 1 3 |
| 6 | 2 4 5 6 1 3 |
| 1 | 1 2 4 5 6 3 |
| 3 | 1 2 3 4 5 6 |

<details><summary>Answers</summary>

- 3 1 2: 1 shifts past 3 (1 shift), 2 shifts past 3 (1 shift): 2 shifts, result 1 2 3.
- Best case O(n): on sorted input every key stays put, one comparison per element (p.3).
- Marking points: every shift written out, not only the end of each pass.

</details>

### BFS · p.9

- Keywords: queue · distance order · O(V + E) · unweighted shortest paths
- Example: A-B, A-C, B-D, C-D, D-E from A → **A, B, C, D, E** (`visuals/bfs.md`)
- Exam cues: "give the BFS order", "shortest path in an unweighted graph", "which data structure"
- Self-test: why does BFS find shortest paths only when the graph is unweighted?

<details><summary>Answers</summary>

- BFS visits vertices in order of the number of edges from the source (p.9). With weights, fewer edges can still cost more, so that order is no longer the shortest distance: use Dijkstra (p.12).
- Pitfall: a stack instead of a queue turns it into DFS, a listed mistake (p.14).

</details>

## Block 2 · Quicksort and the comparison table

### Lomuto partition · p.5

- Keywords: last element is the pivot · in-place · not stable · O(n^2) worst
- Example: 5 3 8 4 2 → pivot 2, nothing is ≤ 2 → **2 | 3 8 4 5** (`visuals/quick.md`, step 7)
- Exam cues: "trace one partition step", "pivot", "worst case input"
- Self-test: partition 4 7 1 6 3 yourself. Why is already sorted input the worst case here?

<details><summary>Answers</summary>

- 4 7 1 6 3, pivot 3: only 1 is ≤ 3 and swaps to index 0 (giving 1 7 4 6 3); then the pivot swaps with the 7: **1 3 | 4 6 7** (from `algo_steps.py quick --data 4,7,1,6,3`, steps 5 and 7).
- Sorted input with a last-element pivot: the pivot is always the maximum, one side is empty every time, O(n^2) (p.5).

</details>

### Sorting comparison · p.6

- Keywords: best / average / worst · stable · extra space
- Example: merge sort is O(n log n) in every case but needs O(n) extra space; quicksort is in-place but not stable
- Exam cues: "compare", "which is stable", "which needs extra memory" (the slide says this table is examined every year)
- Self-test: cover the table below and fill it in from memory.

| | Insertion | Merge | Quick |
|---|---|---|---|
| Best | O(n) | O(n log n) | O(n log n) *(supplement · verify)* |
| Average | O(n^2) | O(n log n) | O(n log n) |
| Worst | O(n^2) | O(n log n) | O(n^2) |
| Stable | yes | yes | **no** |
| Extra space | in-place | O(n) | in-place |

Source: p.6, with p.3–5. The full table with "tell them apart" notes is in `visuals/compare.html`.

## Block 3 · DFS

### DFS · p.10

- Keywords: stack or recursion · go deep, then backtrack · discovery / finish times · alphabetical neighbours
- Example: the Block 1 graph from A → **A, B, D, C, E**; from D, C comes before E alphabetically (`visuals/dfs.md`)
- Exam cues: "give the DFS order", "finish times", "topological order"
- Self-test: on the same graph, why does DFS visit D before C when BFS visits C first?

<details><summary>Answers</summary>

- DFS goes deep: from B it takes B's unvisited neighbour D before returning to A's next neighbour C. BFS finishes every vertex at distance 1 (B, C) before distance 2 (p.9–10).
- Pitfall: BFS uses a queue and DFS a stack; swapping them is a listed mistake (p.14).

</details>

## Block 4 · Dijkstra

### Dijkstra · p.12

- Keywords: settle the smallest · relax edges · non-negative weights · O((V + E) log V)
- Example: the slide graph from A settles A(0), C(1), B(3), D(4), E(7) (p.13)
- Exam cues: "distance table", "shortest path from S", "negative edge"
- Self-test: why does Dijkstra fail with a negative edge?

### Example · slide example from A · p.13

| Settle | A | B | C | D | E |
|---|---|---|---|---|---|
| A (0) | 0 | 4 | 1 | ∞ | ∞ |
| C (1) | 0 | **3** | 1 | 6 | ∞ |
| B (3) | 0 | 3 | 1 | **4** | ∞ |
| D (4) | 0 | 3 | 1 | 4 | 7 |
| E (7) | 0 | 3 | 1 | 4 | 7 |

Matches the settle order on p.13. Step-through page: `visuals/dijkstra.html`.

<details><summary>Answers</summary>

- A settled vertex is never updated again. A negative edge found later could make a settled distance shorter, so the table would be wrong (p.12, p.14).
- Marking points: a row per settled vertex; update B and D when a shorter path appears.

</details>

## Exam cue index

| In the question | Point | Example to recall |
|---|---|---|
| trace, after each pass | Insertion sort · p.3 | 5 2 4 6 1 3 |
| partition, pivot | Lomuto partition · p.5 | 5 3 8 4 2 → 2 3 8 4 5 |
| stable, extra memory, compare | Sorting comparison · p.6 | the table |
| unweighted shortest path, queue | BFS · p.9 | A B C D E |
| finish times, topological | DFS · p.10 | A B D C E |
| distance table, negative edge | Dijkstra · p.12 | A C B D E |

## Mock test (36 min)

1. Trace insertion sort on 4 3 5 1 (8 min).
2. One Lomuto partition of 6 2 9 1 5 (8 min).
3. BFS and DFS order from A on A-B, A-D, B-C, C-D, D-E (8 min).
4. Dijkstra distance table from S on S-A:2, S-B:5, A-B:1, A-C:6, B-C:2 (12 min).

Answers, generated by running the algorithms: `mock-answers.md`. Try first, or send me your answers and I'll check them.

## Final review

Only `visuals/cheatsheet.html` (one A4 page) and the questions you got wrong in the mock.
