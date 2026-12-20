# Question dashboard (multiple-choice practice)

A practice page of A–D questions made from the slides and, when the student has them, past papers. Offer it after the notes ("Do you want a multiple-choice practice page?"), and in every route's self-test step. Evidence: [pedagogy.md](pedagogy.md).

## Contents
- What the page does
- Writing the questions
- Input format
- Commands
- Without code execution

## What the page does

`scripts/quiz.py` writes one self-contained HTML file that makes no network requests:

1. One question at a time. "Think first" hides the options until the student has an answer in mind.
2. After picking an option the student says how sure they are (Got it / Unsure / Guessed).
3. Feedback right away: right or wrong, why the right option is right, why each wrong option is wrong, the page.
4. When the round ends, every wrong or unsure answer comes back, shuffled, until all are right.
5. Results by point; downloads of the mistakes list (Markdown) and Anki cards (CSV). Progress stays in that browser, so "only last time's misses" works on the next visit.

## Writing the questions

- **Every question has a source**: `"source": "p.5"`, or `"supplement": true` for content not in the material. Past-paper style questions also get `"past_paper": "2023 Q3"`; never invent a past-paper question.
- **Wrong options are real mistakes**: confusable concepts, the pitfalls on the cards, the common wrong calculation. Plausible wrong options make students retrieve more than the right answer. No "all of the above" / "none of the above".
- **Explain every wrong option** in `why_wrong`. Feedback on why a lure is wrong stops students from remembering the lure.
- **Theory and algorithms both**: mix `concept`, `why`, `compare`, `apply`, `calculation` and `trace` questions, in the course's question types (`question_types` in the tree).
- **Run what can be run**: answers to calculations and traces come from `algo_steps.py`, `code_trace.py` or code you ran, never from memory.
- **Language**: the course's language, as for the notes ([point-cards.md](point-cards.md), "Language").
- **Spread the right answers** across A–D; the script warns when more than half sit in one position.
- About 2 questions per high point and 1 per medium point; 6 to 20 questions per page.
- **Integrity**: never make questions from a quiz or exam that is in progress (quality-and-integrity.md).

## Input format

```json
{
  "schema": "ezstudy.quiz/1",
  "title": "CPU scheduling · practice",
  "lang": "en",
  "questions": [
    {"id": "q1", "point": "p6", "point_title": "Round robin", "type": "why",
     "stem": "What does RR turn into when the time slice is very large?",
     "options": ["SJF", "FCFS", "Priority scheduling", "SRTF"], "answer": 1,
     "explain": "Each process finishes in one slice, so they run in arrival order.",
     "why_wrong": ["RR never looks at run time.", null, "RR ignores priorities.", "SRTF is preemptive SJF."],
     "source": "p.6"}
  ]
}
```

| Field | Required | Notes |
|---|---|---|
| `stem` | yes | the question |
| `options` | yes | 3 to 5, usually 4 |
| `answer` | yes | index of the right option, 0 = A |
| `explain` | yes | why the right option is right |
| `source` or `supplement` | yes | page(s), or `true` |
| `why_wrong` | strongly advised | one entry per option, `null` for the right one |
| `point`, `point_title` | advised | the tree point id and title; the results group by them |
| `type` | no | `concept`, `why`, `compare`, `apply`, `calculation`, `trace` |
| `past_paper` | no | e.g. `"2023 Q3"`, shown as "Like 2023 Q3" |

## Commands

```bash
python scripts/quiz.py ezstudy-out/questions.json --out ezstudy-out/quiz.html --md ezstudy-out/quiz.md \
  --anki ezstudy-out/anki-cards.csv
```

Fix every `ERROR`, consider every `WARNING`. Give the HTML file; the Markdown (answers folded) is printed for chat. In Anki, import the CSV as "Basic" with HTML allowed; the third column is the point id.

## Without code execution

Ask the questions in chat one at a time: show the stem and options, wait for the answer and how sure the student is, then give the feedback above. Keep a list of the wrong and unsure ones and ask them again at the end.
