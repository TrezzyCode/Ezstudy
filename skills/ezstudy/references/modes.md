# Routes

Three routes share one knowledge tree. Each lists when it fits, its steps and its outputs. The evidence behind the methods is in [pedagogy.md](pedagogy.md).

## Contents
- Choosing and switching
- Exam cram (the flagship)
- Quick start
- Long-term
- Length of output

## Choosing and switching

| Situation | Route |
|---|---|
| Exam in 3 days or less, any goal | Exam cram |
| Needs to use it within days (a project, lab, next lecture), or "get me started" | Quick start |
| 2 weeks or more and wants real mastery | Long-term |
| 4–13 days, goal is score | Exam cram, spread over the days (`--per-day`) |
| 4–13 days, goal is mastery | Long-term with 1–2 weeks (the last days become the slack week) |

Say the recommendation and the reason in one or two sentences, then let the user confirm or switch. Switching keeps the knowledge tree and everything already produced; only the plan and the route's outputs change.

## Exam cram (the flagship)

Goal: the most marks in the hours left. Never promise what will be examined.

1. **Confirm the hours.** Ask for study hours available before the exam (not just the date), and the latest they will study each day. Plan in blocks of hours.
2. **Rank.** Use the priority list (`scripts/priority_list.py`). Order: high and easy first, then high and hard, then medium; low only with time left. Ask once for past papers or the exam scope; re-rank if they arrive.
3. **Plan the blocks.**
   `python scripts/study_plan.py cram ezstudy-out/knowledge-tree.json --hours H [--start "YYYY-MM-DD HH:MM"] [--per-day D] --out ezstudy-out/cram-plan.md`
   It keeps 15% for a timed mock, 10% for the final review and 10% buffer, gives high points time first (shrinking them evenly rather than dropping one when time is tight), and says plainly what it dropped. Without scripts, follow the same rules by hand.
4. **For every point in the plan**, write:
   - **One-line hook**: the thing to remember, in exam words (`waiting = turnaround − burst`).
   - **Common mistake**: the trap students fall into, and how to spot it.
   - **Source**: page numbers.
   Keep each point to about 3 lines. No background, no history.
5. **Self-test per block**: 2–3 questions in the course's question types (`question_types`), answers hidden below. Every second block adds mixed questions from earlier blocks.
6. **Timed mock test** after the last block: by question type, with a time limit. Then give answers, the marking points, and for each wrong answer the cause (concept gap, careless slip, misread). Wrong items go on the mistakes list.
7. **Final review**: only the one-page cheat sheet and the mistakes list. Nothing new.
8. **State the limits** once: priorities are inferred from the material; past papers would make them more accurate.

Outputs: priority list, time-block plan with gantt chart, per-point hooks and mistakes, cheat sheet, comparison table for confusable concepts, timed mock test, mistakes list, knowledge map (high points first).

## Quick start

Goal: be able to use it soon.

1. **Ask what it is for** ("a project that uses sockets", "next lecture on B+ trees"). Pick the target points.
2. **Cut to the path.**
   `python scripts/study_plan.py quick ezstudy-out/knowledge-tree.json --targets p8,p9`
   It returns the targets plus every prerequisite, in dependency order. Without scripts, follow `depends_on` by hand.
3. **For each step**: explain only as far as the use needs; one minimal example that runs (code that you have run, or a worked calculation); "do this, then this".
4. **Mark the pitfalls** that bite beginners.
5. End with a glossary of the terms used.

Outputs: one-page overview, the path with its flowchart, core process flowchart, minimal runnable example, glossary, common pitfalls.

## Long-term

Goal: real mastery by the exam.

1. **Weeks and hours.** Confirm weeks left and hours per day.
2. **Plan stages.**
   `python scripts/study_plan.py long ezstudy-out/knowledge-tree.json --weeks W --per-day H [--start YYYY-MM-DD] --out ezstudy-out/long-plan.md`
   Stages follow dependency order; the last week is kept for slack and mock papers; every stage gets reviews at expanding gaps, capped near 20% of the time left.
3. **Each stage** has a goal, its pages, and a self-test at the end of the week (question types of its points).
4. **Each concept**: understand first (a diagram plus "why does this work?"), then practise.
5. **Reviews** are self-tests, not rereading: flashcards of hooks and short questions on earlier stages, mixed together.
6. Show the plan as a timeline (the gantt chart), never as paragraphs.

Outputs: knowledge map, weekly timeline, a concept map per stage, spaced-review flashcards, end-of-stage self-tests.

## Length of output

Match the time the user has. A guide:

| Time left | Per point | Whole answer |
|---|---|---|
| ≤ 3 hours | hook + mistake (2–3 lines) | priority list, plan, top points, cheat sheet |
| 1–3 days | hook + mistake + 2 questions | as above plus mock test |
| quick start | as long as the use needs | path, example, glossary |
| weeks | full explanation in stages | one stage at a time; do not generate all weeks at once |
