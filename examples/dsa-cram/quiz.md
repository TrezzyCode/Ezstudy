# CS201 Sorting and Graphs · practice questions

Choose first, then open the answer.

**1. One Lomuto partition step on 4 7 1 6 3 (last element is the pivot). What is the array afterwards?** · p.5

- A. 3 1 4 6 7
- B. 1 4 3 6 7
- C. 1 3 4 6 7
- D. 1 3 7 4 6

<details><summary>Answer</summary>

C. Pivot 3. Only 1 is ≤ 3, so it swaps to index 0 (1 7 4 6 3); then the pivot swaps with the first larger element, the 7. (p.5)

Wrong options: A: The pivot does not go to the front; it goes after every element ≤ pivot.; B: The pivot lands right after the elements ≤ 3, at index 1, not index 2.; D: Forgets that the pivot swaps with the 7 (index 1), not that the rest shifts.

</details>

**2. Which of the three sorts in this course is NOT stable?** · p.6, p.14

- A. Quicksort
- B. Merge sort
- C. Insertion sort
- D. Insertion sort and merge sort

<details><summary>Answer</summary>

A. Quicksort is in-place but not stable; calling it stable is a listed mistake. (p.6, p.14)

Wrong options: B: Merge sort is stable (p.4).; C: Insertion sort is stable (p.3).; D: Both are stable.

</details>

**3. You need the fewest hops between two computers in an unweighted network. Which algorithm fits?** · p.9

- A. DFS
- B. BFS
- C. Dijkstra with negative weights
- D. Topological sort

<details><summary>Answer</summary>

B. BFS visits vertices in order of distance from the source, so it finds shortest paths in unweighted graphs. (p.9)

Wrong options: A: DFS goes deep first; its order says nothing about distance.; C: Dijkstra needs non-negative weights and is not needed when every edge counts 1.; D: Topological sort orders a DAG; it does not find paths.

</details>

**4. Why can Dijkstra's algorithm give wrong answers when an edge weight is negative?** · p.12, p.14

- A. It uses a queue instead of a stack
- B. It needs an adjacency matrix
- C. A settled vertex is never updated, but a negative edge could still shorten its distance
- D. Its running time becomes exponential

<details><summary>Answer</summary>

C. Dijkstra settles the vertex with the smallest distance and never revisits it; a later negative edge could make that distance shorter. (p.12, p.14)

Wrong options: A: The data structure is a priority queue either way; that is not the problem.; B: It works with adjacency lists (O((V + E) log V)).; D: The running time does not change; the answers do.

</details>

**5. Edges A-B, A-C, B-D, C-D, D-E. DFS from A, neighbours in alphabetical order. What is the visit order?** · p.10

- A. A, B, C, D, E
- B. A, C, D, B, E
- C. A, B, D, E, C
- D. A, B, D, C, E

<details><summary>Answer</summary>

D. A → B → D (B's only new neighbour) → C (alphabetically before E) → back to D → E. (p.10)

Wrong options: A: That is the BFS order.; B: Starts with C, but B comes first alphabetically.; C: From D, C comes before E alphabetically.

</details>

**6. Insertion sort runs in O(n) on which input?** · p.3

- A. Already sorted input
- B. Reverse-sorted input
- C. Random input
- D. Input with all elements distinct

<details><summary>Answer</summary>

A. On sorted input every key stays where it is: one comparison per element. (p.3)

Wrong options: B: Reverse-sorted input is the worst case, O(n^2).; C: Random input is O(n^2) on average.; D: Distinct values do not help; order does.

</details>
