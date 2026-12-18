# Extracted course material

## [s1] dsa-sorting-graphs.pdf (15 pages, read with pdfplumber)

### s1 p.1: CS201 Data Structures · Weeks 6–
7: Sorting and Graphs
• Lecture notes written for the EzStudy project
• Goal: choose and trace sorting and graph algorithms

### s1 p.2: Why sorting matters
• Many problems get easier on sorted data: binary search, duplicates,
merging
• We compare algorithms by time, extra space and stability

### s1 p.3: Insertion sort
> Priority hint: high (exam words: midterm)
• Grow a sorted prefix; insert the next element by shifting larger ones right
• Best case O(n) on sorted input, worst case O(n^2)
• Stable and in-place
• Midterm: you must trace insertion sort by hand

### s1 p.4: Merge sort
> Priority hint: medium (terms repeated on 3+ pages: O(n log n))
> Bold: O(n log n)
• Divide and conquer: sort both halves, then merge
• T(n) = 2T(n/2) + O(n) = O(n log n) in every case
• Stable; needs O(n) extra space for merging

### s1 p.5: Quicksort
> Priority hint: high (exam words: exam; worked example or exercise; terms repeated on 3+ pages: O(n log n), stable)
> Bold: Lomuto; O(n log n); stable
• Partition around a pivot, then sort both sides
• This course uses Lomuto partition: the last element is the pivot
• Average O(n log n); worst O(n^2), e.g. already sorted input with a last-
element pivot
• In-place but not stable
• Exam: trace one partition step

### s1 p.6: Comparing sorting algorithms
> Priority hint: high (exam words: exam; terms repeated on 3+ pages: O(n log n), stable)
> Bold: O(n log n); stable
• Insertion: O(n) best, O(n^2) average and worst, stable
• Merge: O(n log n) always, stable, O(n) extra space
• Quick: O(n log n) average, O(n^2) worst, not stable
• This comparison table is examined every year

### s1 p.7: Lower bound for comparison sorts
• Any comparison sort needs Ω(n log n) comparisons in the worst case
• Proof idea: a decision tree with n! leaves has height at least log2(n!)

### s1 p.8: Graph representations
• Adjacency matrix: O(V^2) space, O(1) edge lookup
• Adjacency list: O(V + E) space, good for sparse graphs

### s1 p.9: Breadth-first search (BFS)
• Uses a queue; visits vertices in order of distance from the source
• Finds shortest paths in unweighted graphs
• Running time O(V + E) with adjacency lists

### s1 p.10: Depth-first search (DFS)
> Priority hint: high (exam words: exam)
• Uses recursion (or a stack); goes deep before backtracking
• Records discovery and finish times
• Running time O(V + E)
• In exams, visit neighbours in alphabetical order unless told otherwise

### s1 p.11: Topological sort
> Priority hint: medium (bold text)
> Bold: DFS
• Only for directed acyclic graphs (DAGs)
• Order vertices by decreasing DFS finish time
• Alternative: Kahn's algorithm repeatedly removes vertices with in-degree
0

### s1 p.12: Dijkstra's algorithm
> Priority hint: high (exam words: exam, final; terms repeated on 3+ pages: Dijkstra)
> Bold: Dijkstra; non-negative
• Single-source shortest paths with non-negative edge weights
• Repeatedly settle the unsettled vertex with the smallest distance, then
relax its edges
• O((V + E) log V) with a binary heap
• Final exam: run Dijkstra by hand and show the distance table

### s1 p.13: Worked example: Dijkstra
> Priority hint: medium (worked example or exercise)
• Edges: A-B 4, A-C 1, C-B 2, B-D 1, C-D 5, D-E 3 (undirected)
• Source A
• Settle order: A(0), C(1), B(3), D(4), E(7)

### s1 p.14: Common mistakes
> Priority hint: high (exam words: common mistake; terms repeated on 3+ pages: Dijkstra, stable)
> Bold: BFS; Dijkstra; stable
• Forgetting that Dijkstra fails with negative weights
• Using a stack instead of a queue for BFS
• Calling quicksort stable

### s1 p.15: Summary
> Priority hint: medium (summary or review slide; terms repeated on 3+ pages: Dijkstra)
> Bold: BFS; DFS; Dijkstra
• Know the complexity table for the three sorts
• Trace insertion sort and one quicksort partition
• Give BFS and DFS orders
• Run Dijkstra and fill the distance table

