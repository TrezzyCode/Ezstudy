# Data structures and algorithms

Courses differ in conventions (0- or 1-based arrays, partition scheme, tie-breaking, heap order). Always follow the course's convention and say which one a visual uses.

| Topic | Common question types | Best template | Notes |
|---|---|---|---|
| Asymptotic analysis (O, Ω, Θ), recurrences, master theorem | calculation, concept | cheat sheet; step table for recurrence trees | Show each step of unrolling a recurrence; state which master-theorem case applies and why. |
| Arrays, linked lists, stacks, queues | trace, concept | code trace | Pointer updates in insert/delete are the classic trace question. |
| Sorting: bubble, selection, insertion, merge, quick, heap | trace, calculation, comparison | algorithm steps (`bubble`, `selection`, `insertion`, `merge`, `quick`); comparison table | Comparison rows: best/average/worst time, extra space, stable or not, in-place or not. Heap sort needs custom steps. |
| Binary search | trace | algorithm steps (`binary-search`) | Off-by-one in `lo`/`hi` updates is the usual mistake. |
| Hashing: chaining, open addressing, load factor | trace, calculation | step table (custom `array` steps) | Probe sequences for linear/quadratic probing and double hashing. |
| Binary search trees, AVL, red-black trees, B-trees | trace, design | custom steps; Mermaid `flowchart TB` per state | One picture per rotation or split; label the rotation type. |
| Heaps and priority queues | trace | custom `array` steps (array and tree view) | Show sift-up / sift-down with the array index arithmetic. |
| Graph traversal: BFS, DFS | trace | algorithm steps (`bfs`, `dfs`) | Neighbour order changes the answer; use the order the question gives. |
| Shortest paths: Dijkstra, Bellman–Ford, Floyd–Warshall | trace, calculation | algorithm steps (`dijkstra`); custom `table` steps for Floyd | The exam form is usually the distance table per iteration. Dijkstra assumes no negative weights. |
| Minimum spanning tree: Prim, Kruskal | trace, comparison | custom `graph` steps | Kruskal: sorted edge list plus union-find state. |
| Topological sort | trace | custom `graph` steps; knowledge-map style DAG | Several valid orders exist; say which tie-break you use. |
| Dynamic programming (LCS, knapsack, edit distance, LIS) | calculation, trace | algorithm steps (`lcs`, `knapsack`); custom `table` steps | Show the recurrence first, then the table, then the backtrack. |
| Greedy algorithms | concept, comparison | comparison table (greedy vs DP) | The exam asks why greedy is correct, or a counter-example when it is not. |
| Divide and conquer | concept, calculation | flow diagram of the recursion | Pair with the recurrence for its running time. |
