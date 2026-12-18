### Quicksort

> Lomuto partition (last element as pivot). Hoare partition gives different middle steps and the same result.

| Step | State | Note |
|---|---|---|
| 0 | 5 3 8 4 2 | Initial state |
| 1 | 5 3 8 4 2 | Partition [0, 4] |
| 2 | 5 3 8 4 2 | Pivot is the last element a[4]=2 |
| 3 | _5_ 3 8 4 2 | a[0]=5 > pivot, stays right |
| 4 | 5 _3_ 8 4 2 | a[1]=3 > pivot, stays right |
| 5 | 5 3 _8_ 4 2 | a[2]=8 > pivot, stays right |
| 6 | 5 3 8 _4_ 2 | a[3]=4 > pivot, stays right |
| 7 | **2** 3 8 4 **5** | Pivot goes to its final position 0 |
| 8 | 2 3 8 4 5 | Partition [1, 4] |
| 9 | 2 3 8 4 5 | Pivot is the last element a[4]=5 |
| 10 | 2 **3** 8 4 5 | a[1]=3 ≤ pivot, move to the left part at 1 |
| 11 | 2 3 _8_ 4 5 | a[2]=8 > pivot, stays right |
| 12 | 2 3 **4** **8** 5 | a[3]=4 ≤ pivot, move to the left part at 2 |
| 13 | 2 3 4 **5** **8** | Pivot goes to its final position 3 |
| 14 | 2 3 4 5 8 | Partition [1, 2] |
| 15 | 2 3 4 5 8 | Pivot is the last element a[2]=4 |
| 16 | 2 **3** 4 5 8 | a[1]=3 ≤ pivot, move to the left part at 1 |
| 17 | 2 3 **4** 5 8 | Pivot goes to its final position 2 |
| 18 | 2 3 4 5 8 | [1, 1] has at most one element |
| 19 | 2 3 4 5 8 | [4, 4] has at most one element |
| 20 | 2 3 4 5 8 | Done |

**bold** = just swapped or written, _italic_ = being compared
