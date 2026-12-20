# Question dashboard (multiple-choice practice)

A practice page of A–D questions made from the slides and, when the student has them, past papers. Offer it after the notes ("Do you want a multiple-choice practice page?"), and in every route's self-test step. Evidence: [pedagogy.md](pedagogy.md).

## Contents
- What the page does
- Writing the questions
- Input format
- Inside the chat: as an artifact
- Flashcards
- Commands
- Practice in chat: questions and flashcards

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

## Inside the chat: as an artifact

In claude.ai and the Claude apps, show the page **in the conversation** instead of only handing over a file: create an HTML artifact whose content is the generated `quiz.html` (it is one self-contained file, no network). The student then answers questions and flips flashcards right next to the chat. Artifacts block downloads, so the results screen also has Copy buttons for the mistakes list and the Anki text. Still give the file too, for use offline.

## Flashcards

Add `"cards"` to the same JSON to get a Flashcards mode (a Questions / Flashcards switch appears when both exist):

```json
"cards": [{"id": "c1", "point": "1.2", "front": "THREE categories of software paradigm",
           "back": "Software Development Paradigm – Focus on the process of development …", "source": "p.8–10"}]
```

Fronts come from the self-test lines and exam cues of the point cards; backs are the model answers in the course's words, with the page. `"ui": "zh"` keeps the buttons in the student's language when the content is in English.

## Commands

```bash
python scripts/quiz.py ezstudy-out/questions.json --out ezstudy-out/quiz.html --md ezstudy-out/quiz.md \
  --anki ezstudy-out/anki-cards.csv
```

Fix every `ERROR`, consider every `WARNING`. Give the HTML file; the Markdown (answers folded) is printed for chat. In Anki, import the CSV as "Basic" with HTML allowed; the third column is the point id.

## Practice in chat: questions and flashcards

Many students want to practise in the conversation itself, not in a separate file. Always offer both: "Practise here in chat, or open the practice page?" When they choose chat, or when code can't run, quiz them in the chat with the same `questions.json` and point cards. Never dump all the questions with answers at once.

**Multiple choice in chat**

1. Say the round: how many questions, which points, and "answer with a letter, and 1/2/3 for how sure you are (1 got it, 2 unsure, 3 no idea)".
2. Show one question: number, stem, options A–D (shuffled each round), nothing else. Stop and wait.
3. On the answer: right or wrong, why the right option is right, why the option they picked is wrong (`why_wrong`), and the source page. For exam-style courses add the model answer sentence from the slides. Then the next question.
4. Keep a list of wrong and unsure answers. After the round, ask those again (new order) until each one is right.
5. End with the score by point, the points still shaky, and an offer to save them (mistakes list or Anki CSV).

**Flashcards in chat**

Built from the point cards: front = a self-test question or a term from the exam cue index ("Define software paradigm", "THREE categories of software paradigm"); back = the model answer in the course's words, with its page.

1. Show only the front. Stop and wait while the student answers from memory (typing it or saying "show").
2. Show the back. If they typed an answer, mark which marking points they hit and which they missed.
3. Ask them to rate it: 1 got it, 2 unsure, 3 no idea. 2 and 3 come back later in the same session; 1 is done for today.
4. Over several days, a card counts as learned after it is right on 3 different days (modes.md, "Retest").

**Rules for both**

- One item per message, then wait. Do not answer for the student, and do not show the answer before they reply.
- Use the course language for the question and the model answer; feedback in the student's language (bilingual when they asked for it).
- Short commands the student can type: "skip", "hint", "show", "stop", "only my mistakes".
- When the student asked for answers in the slides' wording, the back of a flashcard and the model answer are the slide sentences, cited; anything not in the slides is marked as a supplement.
