# Exam priority

Priorities are inferences. Say so every time, and keep what the material states apart from what you infer.

## Signals, strongest first

1. **The user's information**: past papers, the scope the teacher gave, question types and marks. When the user adds any of these, re-rank and say what moved and why.
2. **Explicit words in the material**: 重点, 考试, 必考, 会考, 注意, exam, important, will be tested. `extract_slides.py` lists them per page, speaker notes included.
3. **Syllabus or grading notes** listing the scope.
4. **A full worked example** of the concept.
5. **Repetition**: the same term on several pages or in the summary slide (`repeated_terms` in `extracted.json`).
6. **Bold or highlighted text**.

High = signal 1 or 2, or two or more of 3 to 6. Medium = one of 3 to 6. Low = none.

## Output

Show two groups:

- **Stated in the material** (`explicit`): quote the words and the page.
- **Inferred** (`inferred`): name the signals.

## Common IT/CS question types

Plan practice around these: short concept answers; code reading and tracing; hand calculation (complexity, scheduling, number bases, SQL results); design (ER diagram, class diagram, flowchart); compare and contrast.

> Stage 3 of the project expands this file with per-type rules.
