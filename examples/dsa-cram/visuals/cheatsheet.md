## CS201 Data Structures · Sorting and Graphs (weeks 6–7)
_Exam cram · tonight_

### How sorts are compared

- **What a stable sort is**: Equal keys keep their original relative order `Supplement · verify`

### Sorting algorithms

- ★ **Insertion sort**: Grow a sorted prefix; O(n) best, O(n^2) worst; stable, in-place `p.3`
- **Merge sort**: Divide and conquer; T(n) = 2T(n/2) + O(n) = O(n log n); stable; O(n) extra space `p.4`
- ★ **Quicksort (Lomuto partition)**: Last element is the pivot; average O(n log n), worst O(n^2); in-place, not stable `p.5`
- ★ **Sorting comparison table**: Best/average/worst time, stability and space for insertion, merge, quick `p.6`
- **Ω(n log n) lower bound**: Any comparison sort needs Ω(n log n) comparisons; decision tree with n! leaves `p.7`

### Representing graphs

- **Adjacency matrix vs list**: Matrix O(V^2) space, O(1) lookup; list O(V+E), good for sparse graphs `p.8`

### Traversal

- ★ **BFS**: Queue; visits by distance; shortest paths in unweighted graphs; O(V+E) `p.9`
- ★ **DFS**: Recursion or stack; discovery/finish times; O(V+E) `p.10`
- **Topological sort**: DAGs only; decreasing DFS finish time, or Kahn's algorithm `p.11`

### Shortest paths

- ★ **Dijkstra's algorithm**: Non-negative weights; settle the closest unsettled vertex, relax its edges; O((V+E) log V) with a heap `p.12–13`
- **Common mistakes**: Dijkstra fails with negative weights; BFS uses a queue, not a stack; quicksort is not stable `p.14`

★ = high priority
