# Visual templates

Seven templates. Pick by what the point is, not by what looks impressive: one picture explains one thing.

## Contents
- Which template
- Shared rules
- Knowledge map
- Flow, state and sequence diagrams
- Algorithm steps
- Code trace table
- Complexity comparison
- Comparison table
- One-page cheat sheet

## Which template

| The point is about… | Template | Chat output | File output |
|---|---|---|---|
| structure of a course or chapter, what to learn first | Knowledge map | Mermaid flowchart | `knowledge_map.py` → HTML |
| a process, protocol, life cycle, pipeline | Flow / state / sequence | Mermaid | — |
| how an algorithm moves data (sort, search, BFS/DFS, Dijkstra, DP table) | Algorithm steps | Markdown step table | `algo_steps.py` → step-through HTML |
| what code does line by line, recursion, call stack | Code trace table | Markdown table | `code_trace.py` → HTML with call stack |
| growth as input size changes | Complexity comparison | Function values | `assets/templates/complexity.html` |
| two to four easily confused things (TCP/UDP, process/thread) | Comparison table | Markdown table | `study_sheets.py compare` → HTML |
| everything for the last look before the exam | One-page cheat sheet | Markdown list | `study_sheets.py cheatsheet` → A4 HTML |
| practising recall with A–D questions | Question dashboard ([question-dashboard.md](question-dashboard.md)) | questions with folded answers | `quiz.py` → practice page + Anki CSV |

Subject-specific advice on which template suits which topic: [cs-topics/](cs-topics/).

## Shared rules

- **Correctness first.** Algorithm steps and code traces come from running the scripts, which execute the real algorithm or code. Without code execution, trace by hand and check each step twice; say "traced by hand" under the output.
- **Citations.** Every row, item and node carries its source page (`p.N`) or the supplement marker ("Supplement · verify"). The scripts refuse input without one.
- **Calm look.** All pages share `assets/templates/base.css` (warm neutrals, one blue accent, orange only for "important"), light and dark modes, and a print stylesheet. Do not add colours.
- **Chat and files.** Every script prints a Markdown version for chat and writes the HTML with `--out`. Give the HTML as a file; it is one self-contained page with no network requests.
- **Size.** Arrays ≤ 16 values, graphs ≤ 12 vertices, DP tables ≤ 12 × 12 (knapsack capacity ≤ 30), comparison ≤ 4 items × 12 rows, cheat sheet one A4 page. Exam examples are small; if the user's input is larger, pick a representative slice and say so.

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

## Flow, state and sequence diagrams

For processes (algorithm flow, compile pipeline), life cycles (process states, TCP states) and message exchanges (handshakes, protocols). Written directly in Mermaid; no script.

- `flowchart LR` for pipelines and decisions, `stateDiagram-v2` for states and transitions, `sequenceDiagram` for messages between parties.
- Every transition or message gets a label saying *why* it happens. Unlabelled arrows are the most common exam mistake.
- At most about 10 states or 12 messages per diagram; split a bigger one.
- Start every diagram with the calm theme line below, and put a one-line source under it (`Source: p.12` or `Supplement · verify`).

```
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#f6f5f4', 'primaryBorderColor': '#a39e98', 'primaryTextColor': '#1f1e1c', 'lineColor': '#a39e98', 'secondaryColor': '#eef5fc', 'tertiaryColor': '#ffffff', 'noteBkgColor': '#fff6dc', 'noteBorderColor': '#8a5a00', 'actorBkg': '#f6f5f4', 'actorBorder': '#a39e98', 'signalColor': '#615d59'}}}%%
```

State diagram (process states):

```
stateDiagram-v2
  direction LR
  [*] --> New
  New --> Ready: admitted
  Ready --> Running: scheduler dispatch
  Running --> Ready: interrupt / time slice over
  Running --> Waiting: I/O or event wait
  Waiting --> Ready: I/O or event done
  Running --> Terminated: exit
  Terminated --> [*]
```

Sequence diagram (TCP three-way handshake):

```
sequenceDiagram
  participant C as Client
  participant S as Server
  Note over S: LISTEN
  C->>S: SYN, seq = x
  Note over C: SYN_SENT
  S->>C: SYN + ACK, seq = y, ack = x + 1
  Note over S: SYN_RCVD
  C->>S: ACK, ack = y + 1
  Note over C,S: ESTABLISHED
```

Mermaid pitfalls: state names with spaces need an id plus a label (`state "Ready queue" as RQ`); quote flowchart labels that contain brackets or `:`; `<br/>` breaks a line inside a label.

## Algorithm steps

Runs the algorithm on the user's small example and records every step, so the picture cannot drift from the real algorithm.

```bash
python scripts/algo_steps.py bubble|selection|insertion|quick|merge --data 5,2,9,1 --out steps.html --md steps.md
python scripts/algo_steps.py binary-search --data 1,3,5,7,9 --target 7 --out steps.html
python scripts/algo_steps.py bfs|dfs --graph "A-B,A-C,B-D" --start A [--directed] --out steps.html
python scripts/algo_steps.py dijkstra --graph "A-B:4,A-C:1,C-B:2" --start A --out steps.html
python scripts/algo_steps.py lcs --a ABCBDAB --b BDCABA --out steps.html
python scripts/algo_steps.py knapsack --weights 1,3,4 --values 15,20,30 --capacity 4 --out steps.html
```

- The page has prev / next / play, keyboard arrows, the pseudocode with the current line highlighted, and a legend. `#step=N` in the URL opens step N.
- Conventions are fixed and stated on the page: quicksort uses Lomuto partition; graph neighbours are visited in alphabetical/numeric order; LCS backtracking prefers "up" on ties; merge takes the left element on ties. **If the course uses a different convention** (Hoare partition, a given neighbour order), say that the middle steps differ and, if it matters, write custom steps.
- Other algorithms (heap sort, AVL rotations, Prim/Kruskal, KMP…): write `steps.json` by hand and render it with `algo_steps.py custom --steps steps.json --out steps.html`. The script validates it first. Shape:

```json
{"kind": "array", "title": "Heap sort", "lang": "en", "pseudocode": ["build max-heap", "..."],
 "steps": [{"array": [4, 10, 3], "caption": "Start", "line": 1, "compare": [0, 1], "swap": [], "sorted": [], "pointers": {"i": 0}}]}
```

`kind` is `array` (needs `array` per step), `graph` (top-level `nodes`, `edges` `[[u, v, weight|null]]`, `directed`; per step `visited`, optional `frontier`, `current`, `edge`, `labels`) or `table` (top-level `row_labels`, `col_labels`; per step `cells`, optional `current`, `sources`, `path`).

## Code trace table

For code-reading questions: what each line changes, recursion, the call stack.

```bash
python scripts/code_trace.py snippet.py --call "fact(3)" --out trace.html --md trace.md [--vars n,rest]
```

- Python only: the script runs the code in a separate process (10 s limit, 300 lines). Each row: line, code, function (indented by call depth), variables changed, return value, output. A line that calls a function is split into the call row and a "(cont.)" row after the call returns, so recursion reads in the order it happens.
- Only trace code the user gave you for study. Never trace code from unknown sources.
- **C, C++, Java and others**: trace by hand into `rows.json` and render with `--rows`. Check each row against the code twice; pointer and array changes are where hand traces go wrong.

```json
{"title": "swap(&a, &b)", "language": "c", "code": "void swap(int *x, int *y) {\n  int t = *x;\n  *x = *y;\n  *y = t;\n}",
 "rows": [{"line": 2, "func": "swap(x=&a, y=&b)", "depth": 1, "stack": ["main", "swap(x=&a, y=&b)"], "changes": {"t": "1"}}]}
```

## Complexity comparison

Copy `assets/templates/complexity.html` as a single file and open it offline. Select the curves
and set N (2–128); the chart samples every integer from 1 to N. Hide n² to rescale the other
curves. Print the current selection on A4. For a custom starting size and the shared stylesheet,
use `_common.render_template("complexity.html", {"N": 32})` from `scripts/`.

## Comparison table

For two to four things that students mix up. Rows are aspects; mark the one or two most examined rows with `"key": true` (they are highlighted; the page can filter to them).

```bash
python scripts/study_sheets.py compare compare.json --out compare.html --md compare.md
```

```json
{"title": "TCP vs UDP", "lang": "en", "items": ["TCP", "UDP"],
 "rows": [{"aspect": "Connection", "values": ["connection-oriented (handshake)", "connectionless"], "source": "p.12", "key": true},
          {"aspect": "Header size", "values": ["20–60 bytes", "8 bytes"], "supplement": true}],
 "tell_apart": ["Needs reliability and order → TCP; needs low delay and can lose packets → UDP."],
 "pitfalls": ["UDP has a checksum too; what it lacks is retransmission."]}
```

Without code execution: the Markdown table is the output; keep the source column.

## One-page cheat sheet

The last thing the student reads before the exam: formulas, one-line definitions, the steps of each hand-calculation, and pitfalls. A4, two columns; printing gives one page.

```bash
python scripts/study_sheets.py cheatsheet --tree ezstudy-out/knowledge-tree.json --draft-out sheet.json   # draft from the tree
python scripts/study_sheets.py cheatsheet sheet.json --out cheatsheet.html --md cheatsheet.md            # after editing
```

- The draft only lists the high and medium points with their summaries. Edit it: cut, add formulas (`"code"` for monospace blocks such as a worked Gantt chart), add a "Pitfalls" section. Then render.
- Item fields: `term`, `text`, `code`, `level` (`high` gets a ★), `source` or `supplement: true`.
- The script warns when the text is over the one-page budget, and the page draws a dashed line where page 2 would start.
