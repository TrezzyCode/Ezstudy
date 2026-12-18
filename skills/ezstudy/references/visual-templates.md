# Visual templates

v0.1 has the knowledge map. Stage 5 adds flow and state diagrams, algorithm step animation, code trace tables, comparison tables and the one-page cheat sheet.

## Knowledge map

Shows the structure of a course or chapter and what to learn first.

- **Input**: the knowledge tree.
- **Output**: a Mermaid flowchart (chat, GitHub) and a self-contained HTML page (`scripts/knowledge_map.py`).
- **Rule**: topics are boxes holding their points; the only arrows mean "learn this first". Never mix tree edges and dependency arrows in one picture.
- **Size**: up to 30 points in one diagram. Beyond that, draw an overview (chapters and topics with counts) and one diagram per chapter.

Writing it by hand (no code execution):

````
```mermaid
flowchart LR
  subgraph t1["Scheduling criteria"]
    direction TB
    p1["Turnaround time · p.2"]
    p2["Waiting time · p.2"]
  end
  subgraph t2["Algorithms"]
    direction TB
    p5["SJF · p.4"]
  end
  p1 --> p2
  p2 --> p5
  class p1,p2,p5 high
  classDef high fill:#fdf1e7,stroke:#b54708,color:#3d2408
  classDef medium fill:#eef5fc,stroke:#0b6bcb,color:#0d2a4a
  classDef low fill:#f6f5f4,stroke:#a39e98,color:#3d3a37
  classDef supp fill:#fff6dc,stroke:#8a5a00,color:#3d2b00,stroke-dasharray:4 3
```
````

- Node label: `title · p.N`; a supplement reads `title · Supplement · verify` and uses class `supp`.
- Node ids: letters, digits and underscores only. Put labels in double quotes; write `#quot;` for a quote inside a label.
- After the diagram, add a one-line legend: orange = high, blue = medium, grey = low, dashed = supplement; arrows = learn first.
