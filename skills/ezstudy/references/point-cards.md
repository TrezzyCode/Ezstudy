# Point cards: how each knowledge point is written

Every knowledge point in the notes, in every route, is one card with four lines and a folded answer. The format is built so the student tests themself before reading the answer, and can go from the words in an exam question to the point and its example. The evidence behind it is in [pedagogy.md](pedagogy.md).

## Contents
- The card
- The four lines
- Key sentences instead of a Keywords line
- Theory points and algorithm points
- Answers
- Exam cue index
- Language
- By route

## The card

```markdown
### Round robin (RR) · p.5
- Keywords: time slice · preemption · back of the ready queue · context switch
- Example: q=2, P1=5, P2=3 → P1 P2 P1 P2 P1 (p.6)
- Exam cues: "time quantum", "draw the Gantt chart", "average waiting time"
- Self-test: what does RR turn into when the time slice is very large?

<details><summary>Answers</summary>

- It becomes FCFS. Pitfall: a preempted process goes to the back of the queue, not the front (p.5).

</details>
```

Chinese labels work the same: `关键词：` `例子：` `题眼：` `自测：` and `<details><summary>答案</summary>`.

## The four lines

| Line | What goes in it | Rules |
|---|---|---|
| **Keywords** / 关键词 | 3 to 5 key terms of the point, separated by ` · ` | Terms from the slides, in the words the exam uses. Fewer than 3 or more than 5 triggers a `LAYOUT:` warning. |
| **Example** / 例子 | one concrete case, with its page | From the material when it has one. An example you made up is marked "Supplement · verify". Calculations and traces come from the scripts. |
| **Exam cues** / 题眼 | the words that, seen in an exam question, tell the student this point is being tested | Quote them. Take them from past papers when there are any, else from how the slides phrase tasks ("trace", "compare", "show the table"). |
| **Self-test** / 自测 | one question to answer before opening the answer | Never a yes/no question. Rotate the kinds below. |

The export prints the four lines as a labelled column: keywords as small tags, exam cues on a pale tint, the self-test in blue with three boxes to tick (Got it / Unsure / No idea, 会 / 不确定 / 不会). Unsure and No idea go on the mistakes list (modes.md, "Retest").

## Key sentences instead of a Keywords line

Isolated keywords lose the sentence that earns the mark. For theory points, and whenever the student will write answers in the slides' words, replace the Keywords line with **Key points**: the slide's own sentence, trimmed to its key words and the words that belong with them, with the key words in **bold**.

```markdown
### Software paradigm · p.6
- Key points:
  - Software paradigm **refers to** a **theoretical framework** guiding the **development and structure** of software systems.
  - 软件范式指的是一个理论框架，指导软件系统的开发和结构。
- Example: e.g. the object-oriented paradigm guides developers to structure a hotel booking system as objects. (Supplement · verify)
  - 例如：面向对象范式指导开发者把酒店订房系统组织成对象。
- Exam cues: "define the term software paradigm"
- Self-test: write the definition from memory.
```

- Trim, don't paraphrase: drop filler ("It is a process that involves…", "In other words"), keep the slide's terms and verbs in their order. 1–3 bold terms per sentence; the export highlights them.
- One sentence per sub-item. When the student wants a bilingual layout, put the translation as the next sub-item; the export prints it in a muted colour under the English line. Do the same under the Example line and in the answers (English line, then its translation as a nested bullet).
- **Example = one that scores**: a sentence the student could write in the exam to earn the "example" mark, tied to the point (the slide's own example first, else a scenario from the past papers, else a supplement marked "Supplement · verify").
- The answers keep the full slide sentences (what to write), each with its page, so the card is for learning and the answer is for writing.
- The lint accepts a card with a Key points line instead of Keywords; it warns when the key sentences have no bold words.

## Theory points and algorithm points

Most university CS is theory (layers, deadlock conditions, normal forms, ACID, design principles, virtual memory), not only algorithms. The card is the same; the example and the self-test change.

| Point type (`type` in the tree) | Example line | Self-test kinds |
|---|---|---|
| `definition`, `rule` (theory) | an everyday analogy plus a case in a real system ("two people each holding one chopstick"; "two threads taking locks in opposite order") | recall the parts ("list the four conditions"), explain why ("why does TCP need a three-way handshake?"), apply to a case ("which normal form does this table break?") |
| `comparison` | the one difference examiners ask about | tell them apart ("process vs thread: what do threads share?"); use a comparison table for the details |
| `algorithm`, `example`, `code` | a small input and its result, from `algo_steps.py` / `code_trace.py` | trace a new small input, predict the next step, give the cost and why |

For theory points, the answer lists the **marking points** (one point, one mark), since theory is usually examined as short answers. That is the theory equivalent of a worked example.

## Answers

- Put each card's answer in `<details><summary>Answers</summary> … </details>` (or `答案`) right after the card, or after the card's `### Example` box.
- The answer holds what was cut from the card: the one-line hook, the pitfall, the marking points.
- In the exported PDF and Word file, these answers move to the end of their `##` section, numbered like their cards, so the student cannot see the answer while answering. In chat they stay folded.

## Exam cue index

At the end of the notes, add a table that goes from the words in a question to the point:

```markdown
## Exam cue index

| In the question | Point | Example to recall |
|---|---|---|
| time quantum, Gantt chart | Round robin · p.5 | q=2: P1 P2 P1 P2 P1 |
| average waiting time, optimal | SJF · p.7 | P4 P1 P3 P2 |
```

Sort it by the cue words. Use the same cues as the cards.

## Language

Write the notes, keywords, exam cues, self-tests and quiz questions in the **language the course is taught and examined in**, which is usually the language of the slides. Most university CS courses are taught and answered in English, so English slides get English notes even when the student chats in Chinese: the student has to recognise and write these terms in the exam. Chat replies still follow the student's language.

When the student chats in another language than the slides, say which language the notes use and offer one alternative once: "bilingual" keeps every term, keyword, exam cue and question in the course language and adds a short explanation in the student's language after the example and in the answers.

## By route

| Route | Card |
|---|---|
| Exam cram | all four lines, as short as they can be; only the points in the plan |
| Quick start | the example is a minimal example that runs (code you have run, or a worked calculation) |
| Long-term | the answer adds a "why does this work?" line; cards are written one stage at a time |
