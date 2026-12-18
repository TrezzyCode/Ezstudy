### Insertion vs merge vs quick sort

| Aspect | Insertion sort | Merge sort | Quicksort (Lomuto) | Source |
|---|---|---|---|---|
| Idea | Grow a sorted prefix, shift larger elements right | Sort both halves, then merge | Partition around the last element, then sort both sides | p.3, p.4, p.5 |
| **Best** | O(n), already sorted | O(n log n) | O(n log n) | p.6 (quick: supplement) |
| **Average** | O(n^2) | O(n log n) | O(n log n) | p.6 |
| **Worst** | O(n^2) | O(n log n) | O(n^2), e.g. sorted input with a last-element pivot | p.5, p.6 |
| **Stable?** | Yes | Yes | No | p.6, p.14 |
| Extra space | In-place | O(n) for merging | In-place | p.3, p.4, p.5 |

**key difference** = the difference most often examined

**Tell them apart**

- Only merge sort is O(n log n) in every case; only quicksort is not stable.
- Insertion sort is the one that gets faster on nearly sorted input.

**Common mix-ups**

- Calling quicksort stable (p.14).
- Forgetting quicksort's O(n^2) worst case on already sorted input with a last-element pivot (p.5).
