### Breadth-first search · A

> Neighbours are visited in alphabetical or numeric order; follow the question if it says otherwise.

| Step | Current | Visited | queue | Note |
|---|---|---|---|---|
| 0 | — | — | A | Start at A |
| 1 | A | A | — | Visit A |
| 2 | A | A | B | B not visited, add to the queue |
| 3 | A | A | B C | C not visited, add to the queue |
| 4 | B | A B | C | Visit B |
| 5 | B | A B | C | A already visited or in the queue, skip |
| 6 | B | A B | C D | D not visited, add to the queue |
| 7 | C | A B C | D | Visit C |
| 8 | C | A B C | D | A already visited or in the queue, skip |
| 9 | C | A B C | D | D already visited or in the queue, skip |
| 10 | D | A B C D | — | Visit D |
| 11 | D | A B C D | — | B already visited or in the queue, skip |
| 12 | D | A B C D | — | C already visited or in the queue, skip |
| 13 | D | A B C D | E | E not visited, add to the queue |
| 14 | E | A B C D E | — | Visit E |
| 15 | E | A B C D E | — | D already visited or in the queue, skip |
| 16 | — | A B C D E | — | Done |
