### Dijkstra shortest paths · A

> Neighbours are visited in alphabetical or numeric order; follow the question if it says otherwise.

| Step | Current | Visited | Distance A | Distance B | Distance C | Distance D | Distance E | Note |
|---|---|---|---|---|---|---|---|---|
| 0 | — | — | 0 | ∞ | ∞ | ∞ | ∞ | Start at A |
| 1 | A | A | 0 | ∞ | ∞ | ∞ | ∞ | Closest unsettled vertex is A (0), settle it |
| 2 | A | A | 0 | 4 | ∞ | ∞ | ∞ | Relax A→B: ∞ → 4 |
| 3 | A | A | 0 | 4 | 1 | ∞ | ∞ | Relax A→C: ∞ → 1 |
| 4 | C | A C | 0 | 4 | 1 | ∞ | ∞ | Closest unsettled vertex is C (1), settle it |
| 5 | C | A C | 0 | 3 | 1 | ∞ | ∞ | Relax C→B: 4 → 3 |
| 6 | C | A C | 0 | 3 | 1 | 6 | ∞ | Relax C→D: ∞ → 6 |
| 7 | B | A C B | 0 | 3 | 1 | 6 | ∞ | Closest unsettled vertex is B (3), settle it |
| 8 | B | A C B | 0 | 3 | 1 | 4 | ∞ | Relax B→D: 6 → 4 |
| 9 | D | A C B D | 0 | 3 | 1 | 4 | ∞ | Closest unsettled vertex is D (4), settle it |
| 10 | D | A C B D | 0 | 3 | 1 | 4 | 7 | Relax D→E: ∞ → 7 |
| 11 | E | A C B D E | 0 | 3 | 1 | 4 | 7 | Closest unsettled vertex is E (7), settle it |
| 12 | — | A C B D E | 0 | 3 | 1 | 4 | 7 | Done |
