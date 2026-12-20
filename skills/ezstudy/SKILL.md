---
name: ezstudy
description: Turns IT/CS lecture slides (PDF, PPTX), notes, or a one-line learning goal into visual study materials with page citations - a knowledge map, exam-priority list, self-test point cards, a multiple-choice practice page and a study route picked by time left (long-term, quick start, or exam cram). Use when a student shares course slides or asks to review, cram, plan or learn a computer science topic, e.g. "help me review", "here are my lecturer's slides", "exam tomorrow", "how do I learn X", "make a knowledge map", "get me up to speed on X", "帮我复习", "这是老师的slide", "明天考试", "怎么学", "做个知识地图", "快速上手". Do not use for casual chat, for writing or debugging code, or for doing graded homework, lab reports or live exam questions.
license: MIT
compatibility: Works without code execution. Python 3 scripts are optional accelerators (standard library; pdfplumber or pypdf improve PDF reading).
metadata:
  version: "0.1.0"
  repository: "https://github.com/TrezzyCode/Ezstudy"
---

# EzStudy

Turn course material into visual study materials and a plan that fits the time the student has left.
Chat replies follow the user's language. The study materials (notes, keywords, exam cues, questions) follow the language the course is taught and examined in, usually the slides' language: most university CS is taught and answered in English, so English slides get English notes even in a Chinese chat. Say which language you used, and offer once a bilingual version (course-language terms plus a short explanation in the user's language). Scripts speed things up; every step also works without them.

## Workflow

Copy this checklist into your reply and keep it updated:

```
EzStudy progress:
- [ ] 1. Read the material
- [ ] 2. Diagnose (one message)
- [ ] 3. Build the knowledge tree
- [ ] 4. Recommend a route
- [ ] 5. Generate the materials
- [ ] 6. Self-check
- [ ] 7. Offer PDF / Word export
```

### 1. Read the material

Inputs: slide files, textbook excerpts, pasted notes, a one-line goal, or a mix.

- **Code execution available**: run
  `python scripts/extract_slides.py FILE [FILE ...] --out-dir ezstudy-out`
  then read `ezstudy-out/extracted.md`. It keeps page numbers, speaker notes and bold text, gives each page a priority hint, and saves unread pages as images in `ezstudy-out/unread-pages/` for you to look at.
- **No code execution, or the script fails**: read the attachment directly. Chat can read PDFs (charts too up to 100 pages) but not PPTX: ask the user to export to PDF or paste the slide text. Never stop with an error; always offer the next way in. Details: [references/no-script-fallback.md](references/no-script-fallback.md).
- **Only a goal, no material**: continue. Every point you produce is then a supplement (step 3) and must be marked so.

Tell the user which pages could not be read (scanned pages, text inside images) before going on. If the user has past papers or the exam scope, ask for them: they sharpen priorities more than anything else.

### 2. Diagnose in one message

Ask only what the user has not already said, all in one message, each with options:

1. Time until the exam or deadline (hours / days / weeks)
2. Current level (new to it / went to lectures / mostly know it)
3. Time per day they can spend
4. Goal: real mastery, or pass with the best score

Do not stop to wait for answers. Work that does not depend on them (reading, the knowledge tree, priorities) goes ahead in the same reply; for the rest, assume the defaults (exam in 2 weeks, attended lectures, 2 h/day, score), say which ones you assumed, and redo the plan if the user corrects them.

### 3. Build the knowledge tree

Split into chapter → topic → point. Follow [references/knowledge-tree.md](references/knowledge-tree.md) for the JSON format and the rules. The core rules:

- Every point cites its source pages. Content not in the material is `"supplement": true` and shown as "Supplement · verify".
- Importance is high / medium / low with a stated basis. Keep "the material says so" (`explicit`) apart from "I infer it may be tested" (`inferred`). Signals: [references/exam-prioritization.md](references/exam-prioritization.md).
- Never invent page numbers, definitions, formulas or exam topics.

Save it as `ezstudy-out/knowledge-tree.json` when you can write files. For the exam priority list (and re-ranking with past papers) run
`python scripts/priority_list.py ezstudy-out/knowledge-tree.json --extraction ezstudy-out/extracted.json --out ezstudy-out/priority-list.md`.

### 4. Recommend a route

| Time left | Goal | Route |
|---|---|---|
| ≤ 3 days | any | Exam cram (the best-polished route) |
| 4–13 days | score | Exam cram spread over the days |
| days, or "need to use it soon" | use it | Quick start |
| ≥ 2 weeks (or 4–13 days and mastery) | mastery | Long-term |

State the recommendation and why in one or two sentences, and let the user switch. Switching reuses the same knowledge tree; do not re-read the material. Then plan it:
`python scripts/study_plan.py cram|quick|long ezstudy-out/knowledge-tree.json ...` (arguments in [references/modes.md](references/modes.md)).
Route steps, outputs and output length: [references/modes.md](references/modes.md). Why the methods work: [references/pedagogy.md](references/pedagogy.md).

### 5. Generate the materials

Start with an overview. Usually that is the knowledge map; for the quick-start route the path flowchart from `study_plan.py quick` is the overview, and the map is optional when the tree has fewer than 8 points:

- **With code execution**:
  `python scripts/knowledge_map.py ezstudy-out/knowledge-tree.json --extraction ezstudy-out/extracted.json --out-dir ezstudy-out`
  It checks the tree (unknown ids, cycles, pages that do not exist or were unread) and writes `knowledge-map.mmd` and a self-contained `knowledge-map.html`. Fix every ERROR and run again. Show the Mermaid in chat and give the HTML file.
- **Without code execution**: write the Mermaid yourself, following [references/visual-templates.md](references/visual-templates.md).

Then the route's other outputs from [references/modes.md](references/modes.md).

**Every knowledge point is a point card** ([references/point-cards.md](references/point-cards.md)): `### Title · p.N`, then four lines (Keywords: 3–5 terms, or for theory a Key points line: the slide's sentences trimmed to their **bold** key words, with an optional translation under each · Example: one concrete case that would score, with its page · Exam cues: the words in a question that point here · Self-test: one question), then the answer folded in `<details>`. Theory points (definitions, principles, comparisons) get an analogy plus a real-system case and "why / apply / tell apart" questions with marking points; algorithm points get a traced example. End the notes with an exam cue index table.

**Question dashboard**: offer multiple-choice questions and flashcards built from the slides and any past papers, with feedback on every option and retests of misses, as a practice page with a Questions / Flashcards switch, shown **in the conversation as an HTML artifact** where artifacts are available (or asked one item per message in chat): `python scripts/quiz.py ezstudy-out/questions.json --out ezstudy-out/quiz.html --anki ezstudy-out/anki-cards.csv` ([references/question-dashboard.md](references/question-dashboard.md)).

Visuals, using the template that fits each point:

| Point is about | Template | Script |
|---|---|---|
| a process, life cycle, protocol | flow / state / sequence diagram | Mermaid, written directly |
| how an algorithm moves data | step-by-step page | `scripts/algo_steps.py` |
| what code does line by line, recursion | trace table with call stack | `scripts/code_trace.py` |
| things students confuse | comparison table | `scripts/study_sheets.py compare` |
| the last look before the exam | one-page A4 cheat sheet | `scripts/study_sheets.py cheatsheet` |
| practising recall | A–D question dashboard | `scripts/quiz.py` |

Commands, input formats and conventions: [references/visual-templates.md](references/visual-templates.md). Which template suits which topic in DSA, OS, networks, databases, architecture and OOP/SE: [references/cs-topics/](references/cs-topics/README.md). Algorithm steps and code traces must come from the scripts (they run the real algorithm or code) or be hand-traced and checked twice. One diagram explains one thing; keep output length in line with the time the user has.

### 6. Self-check

Before handing over, check against the material:

- Every cited page exists and says what you claim.
- Every point card has 3–5 keywords, an example, exam cues and a self-test with a folded answer; quiz answers that are calculations or traces were run.
- Supplements are marked. Inferred exam points are labelled as inferred.
- Code, algorithms and complexity are traced or run, not guessed.
- List the pages you could not read.

End with one line: exam priorities are inferred from the material; the teacher's instructions take precedence, and past papers would make them more accurate.

### 7. Offer PDF / Word export

After producing notes, ask once whether the user wants them as PDF, Word, or both. Then follow [references/export.md](references/export.md) exactly. In short:

1. Write the notes as Markdown that follows the authoring rules in export.md: one `#` title, then per `##` section one point card per knowledge point (`### Point · p.N` + Keywords / Example / Exam cues / Self-test lines + `<details>` answer; these print as cards on a paper-notebook page, with the answers moved to the end of the section), `### Example …` / `### Self-test` / `### Answers` for boxes, tables of 6 columns or fewer, code lines under 88 characters, no raw HTML except `<details>`.
2. Run `python scripts/export_notes.py ezstudy-out/notes.md --pdf ezstudy-out/notes.pdf --docx ezstudy-out/notes.docx --course "<course name>" --preview ezstudy-out/preview`. Fix every `LAYOUT:` warning in the Markdown and export again.
3. Look at the preview images before sending. If anything overlaps, is cut off, or runs off the page, fix the Markdown and export again.

**Use this script for every PDF and Word file.** Do not build them another way (a general PDF/Word skill, pandoc, LibreOffice, python-docx, reportlab code you write, or printing the chat). Those ignore the EzStudy layout and are the usual cause of overlapping, unreadable pages. Only when the script cannot run at all, follow the fallback section of export.md.

## Rules

Details and examples: [references/quality-and-integrity.md](references/quality-and-integrity.md).

- **Cite and mark**: every point has its source page; anything not in the material is marked "补充·待核实 / Supplement · verify". Never invent definitions, formulas, page numbers or exam topics; when unsure, say so.
- **Verify technical content**: run code that can run; algorithm steps and code traces come from the scripts or are hand-traced twice and labelled.
- **Fit the time left**: the cram route is short and only covers high-priority points; never pour the whole course into it.
- **Academic integrity**: help the student understand, review and self-test. Do not write graded homework, lab reports, project code to submit, or answers to a quiz or exam in progress. If a request looks live or graded (quiz-platform text, a timer, "due", "graded"), say why in one sentence and switch to guided hints with a similar worked example. Exam priorities are inferences; the teacher's instructions take precedence.
- **Privacy**: material is processed only in the current environment. Scripts never use the network. Do not send the material to other services.
