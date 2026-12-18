# Exam priority

Priorities are inferences. Say so every time, and keep what the material states apart from what you infer.

## Contents
- Signals and levels
- Page hints from the script
- Past papers and exam scope
- Output
- IT/CS question types

## Signals and levels

Strongest first:

1. **The user's information**: past papers, the scope the teacher gave, question types and marks.
2. **Explicit words** in slides or speaker notes: 重点, 考试, 必考, 会考, 注意, exam, important, will be tested.
3. **Syllabus or grading notes** that list the scope.
4. **A full worked example** or exercise on the concept.
5. **Repetition**: the term appears on several pages, or again on the summary slide.
6. **Bold or highlighted text**.

| Level | Rule |
|---|---|
| high | signal 1 or 2, or two or more of 3–6 |
| medium | one of 3–6 |
| low | none |

`exam_signal` is `explicit` only for signals 1–3 (someone said it is examined). Everything else is `inferred`, even when it is high. Write the signal in `importance_basis` with its page, e.g. "p.5 notes: 'asked every year'".

## Page hints from the script

`extract_slides.py` gives every page `signals`: a score, a hint (`high`, `medium`, `low`) and the reasons (exam words, worked example, summary slide, repeated or bold terms). Use them as a starting point, then judge per point: a page can hold one examinable point and three minor ones.

## Past papers and exam scope

When the user provides past papers:

1. Extract them into their own folder: `python scripts/extract_slides.py past.pdf --out-dir ezstudy-out/past`.
2. Run `python scripts/priority_list.py ezstudy-out/knowledge-tree.json --extraction ezstudy-out/extracted.json --past-papers ezstudy-out/past/extracted.json --out ezstudy-out/priority-list.md`.
   A point whose title or `keywords` appear in a past paper becomes high and explicit; the list ends with every change and its reason.
3. Read the past papers yourself too: matching is by words, so a question that describes a concept without naming it is missed. Add such points by hand and say why.
4. Tell the user what moved: "RR moved from medium to high: it appears in the 2025 paper, question 1."

Without scripts, do the same comparison by reading, and list the changes the same way.

When the user gives the exam scope or mark distribution, points outside the scope drop to low (keep them, marked "outside the stated scope"), and question types with more marks come first in practice.

Never promise that a topic will be examined.

## Output

The priority list has three groups, in this order:

1. **Stated in the material** (`explicit`): quote the words and page.
2. **Inferred**: name the signals.
3. **Supplements** beyond the material: to verify.

Within a group, cram order: high and easy first, then high and hard, then medium, then low. Columns: point, importance, difficulty, question types, source pages, basis. `scripts/priority_list.py` produces exactly this; without scripts, write the same Markdown table.

End with: priorities are inferred; the teacher's instructions take precedence; past papers make the list more accurate.

## IT/CS question types

| Type (`question_types`) | What it asks | Typical courses | How to practise |
|---|---|---|---|
| `concept` short answer | define, explain why, list properties | all | one-sentence definition + one reason it matters |
| `trace` code reading and tracing | output of code, variable values, recursion, pointers | programming, DSA | line-by-line variable table, call stack |
| `calculation` hand calculation | complexity, scheduling times, number bases, subnetting, SQL results, page replacement | DSA, OS, networks, databases, computer organisation | step table with every intermediate value |
| `design` | ER diagram, class diagram, flowchart, normalisation | databases, OOP, software engineering | draw, then check against the requirements one by one |
| `comparison` | A vs B (TCP/UDP, process/thread, B-tree/B+ tree) | all | comparison table on 4–6 dimensions |
