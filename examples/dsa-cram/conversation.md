# Conversation

A reconstructed session showing how this example was produced. The material is a 15-page lecture written for this project (`input/dsa-sorting-graphs.pdf`); no real course slides are used.

---

**Student** *(attaches `dsa-sorting-graphs.pdf`)*

> Exam tomorrow morning, I have about 4 hours tonight. Help me review this.

**EzStudy**

1. Reads the PDF page by page (`extract_slides.py`): 15 pages, all with text, exam signals found on p.3, 5, 6, 10, 12, 14 → `extracted.md`.
2. Diagnosis: the time (one evening) and the goal (exam) are already given, so it does not ask again. Route: **exam cram**.
3. Writes the knowledge tree with page citations (`knowledge-tree.json`), checks it and draws the map (`knowledge-map.html`).
4. Ranks exam priorities, separating what the slides state from what is inferred (`priority-list.md`).
5. Plans 4 hours in blocks with breaks, a timed mock test and a final review (`cram-plan.md`).
6. Generates the traces by running the algorithms, using the course's conventions: Lomuto partition (p.5), alphabetical neighbours (p.10) (`visuals/*.html`, `visuals/*.md`).
7. Builds the sorting comparison table (`visuals/compare.html`) and a one-page A4 cheat sheet (`visuals/cheatsheet.html`).
8. Replies with the cram notes: [`cram.md`](cram.md). It ends by asking whether to export PDF or Word.

**Student**

> both

**EzStudy**

Exports with `export_notes.py`: [`cram-notes.pdf`](cram-notes.pdf) and [`cram-notes.docx`](cram-notes.docx).

**Student** *(after the mock test)*

> Q2 I got 1 2 | 6 9 5?

**EzStudy** *(checks against `mock-answers.md`, does not just print the answer)*

> Close, but the pivot is 5 and it must end up between the smaller and larger elements. After scanning, 2 and 1 are on the left (positions 0–1), so the pivot swaps into position 2: 2 1 **5** 6 9. Your array puts 5 last, which means the final swap was skipped. Redo the last step and compare with step 7 in `mock-answers.md`.
