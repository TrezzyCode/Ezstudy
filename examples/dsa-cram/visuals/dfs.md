### Depth-first search · A

> Neighbours are visited in alphabetical or numeric order; follow the question if it says otherwise.

| Step | Current | Visited | stack | Note |
|---|---|---|---|---|
| 0 | — | — | — | Start at A |
| 1 | A | A | A | Visit A |
| 2 | A | A | A | B not visited, add to the stack |
| 3 | B | A B | A B | Visit B |
| 4 | B | A B | A B | A already visited or in the stack, skip |
| 5 | B | A B | A B | D not visited, add to the stack |
| 6 | D | A B D | A B D | Visit D |
| 7 | D | A B D | A B D | B already visited or in the stack, skip |
| 8 | D | A B D | A B D | C not visited, add to the stack |
| 9 | C | A B D C | A B D C | Visit C |
| 10 | C | A B D C | A B D C | A already visited or in the stack, skip |
| 11 | C | A B D C | A B D C | D already visited or in the stack, skip |
| 12 | D | A B D C | A B D | All neighbours of C done, backtrack |
| 13 | D | A B D C | A B D | E not visited, add to the stack |
| 14 | E | A B D C E | A B D E | Visit E |
| 15 | E | A B D C E | A B D E | D already visited or in the stack, skip |
| 16 | D | A B D C E | A B D | All neighbours of E done, backtrack |
| 17 | B | A B D C E | A B | All neighbours of D done, backtrack |
| 18 | A | A B D C E | A | All neighbours of B done, backtrack |
| 19 | A | A B D C E | A | C already visited or in the stack, skip |
| 20 | — | A B D C E | — | All neighbours of A done, backtrack |
| 21 | — | A B D C E | — | Done |
