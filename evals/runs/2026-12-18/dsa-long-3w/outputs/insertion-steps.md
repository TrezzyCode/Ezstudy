### Insertion sort

| Step | State | Note |
|---|---|---|
| 0 | 5 2 4 6 1 3 | Initial state |
| 1 | 5 2 4 6 1 3 | Take key = a[1] = 2 |
| 2 | 5 **5** 4 6 1 3 | a[0]=5 > key, shift right |
| 3 | **2** 5 4 6 1 3 | Put key at position 0 |
| 4 | 2 5 4 6 1 3 | Take key = a[2] = 4 |
| 5 | 2 5 **5** 6 1 3 | a[1]=5 > key, shift right |
| 6 | 2 **4** 5 6 1 3 | Put key at position 1 |
| 7 | 2 4 5 6 1 3 | Take key = a[3] = 6 |
| 8 | 2 4 5 **6** 1 3 | Put key at position 3 |
| 9 | 2 4 5 6 1 3 | Take key = a[4] = 1 |
| 10 | 2 4 5 6 **6** 3 | a[3]=6 > key, shift right |
| 11 | 2 4 5 **5** 6 3 | a[2]=5 > key, shift right |
| 12 | 2 4 **4** 5 6 3 | a[1]=4 > key, shift right |
| 13 | 2 **2** 4 5 6 3 | a[0]=2 > key, shift right |
| 14 | **1** 2 4 5 6 3 | Put key at position 0 |
| 15 | 1 2 4 5 6 3 | Take key = a[5] = 3 |
| 16 | 1 2 4 5 6 **6** | a[4]=6 > key, shift right |
| 17 | 1 2 4 5 **5** 6 | a[3]=5 > key, shift right |
| 18 | 1 2 4 **4** 5 6 | a[2]=4 > key, shift right |
| 19 | 1 2 **3** 4 5 6 | Put key at position 2 |
| 20 | 1 2 3 4 5 6 | Done |

**bold** = just swapped or written, _italic_ = being compared
