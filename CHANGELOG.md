# Changelog

All notable changes to this project are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

Learning-science update. Evidence and reasoning: `skills/ezstudy/references/pedagogy.md`.

### Added
- Point cards in every route: `Keywords` (3-5) / `Example` / `Exam cues` / `Self-test` (zh: 关键词 / 例子 / 题眼 / 自测), with the answer folded or moved to the end of the section, confidence boxes, and an exam cue index that maps words seen in a question back to the point and example. Works for theory points as well as algorithms (`references/point-cards.md`).
- Question dashboard: `scripts/quiz.py` turns `questions.json` (from slides or past papers) into an offline multiple-choice page with confidence ratings, instant feedback, retry rounds until every miss is right, and mistakes / Anki CSV downloads; also `--md` and `--anki` (`references/question-dashboard.md`).
- Retest loop: `study_plan.py` adds a 15-minute retest at the start of each later day; a point counts as learned after it is answered right on 3 different days.
- Flashcards mode on the practice page (`"cards"` in `questions.json`), and the page can be shown inside the conversation as an artifact; Copy buttons where downloads are blocked.
- Key points line on cards: the slide's sentences trimmed to their key words in bold, with an optional translation line under each; examples chosen to score.
- Language rule: materials follow the course language (English labels supported throughout), with a bilingual offer.
- Examples: `dsa-cram` notes rewritten as English point cards with an English quiz; Chinese quiz for `os-scheduling`.

### Fixed
- Bilingual notes (English model answers, Chinese glosses) no longer get Chinese letter spacing; bold labels inside answers stay in the answer.

### Changed
- Notebook PDF / Word typography (sample "B"): 11.5pt with 1.75 line height, a little letter spacing for Chinese (.045em) and almost none for English, justified Chinese paragraphs, labelled field column. Answers move to the end of each section in all three engines.

## [0.1.0] - 2026-12-19

First public release.

### Release and distribution
- Claude Code plugin manifest and marketplace (`.claude-plugin/`): `/plugin install ezstudy --marketplace TrezzyCode/Ezstudy`. Plugin icon from the logo.
- `tools/package_skill.py` builds `dist/ezstudy-v<version>.zip` (one `ezstudy/` folder, fixed timestamps) for claude.ai / Cowork upload and the GitHub Release.
- Launch kit in `docs/launch/`: release checklist with directory submission rules, post drafts per channel, a 4-week calendar and good-first-issue drafts.

### Added
- Quality and integrity rules in `SKILL.md` and `references/quality-and-integrity.md`: cite every point, mark supplements, verify technical content by running it, fit the output to the time left, switch to guided help for live quizzes and graded work.
- Evaluation set (`evals/`): 9 cases across algorithms, OS, networking and databases; long slides, short notes and one-line goals; 3 weeks, 3 days and 3 hours; plus two integrity cases and one negative trigger. `evals/check.py` runs the automatic checks. Report: `evals/REPORT.md`.
- `SECURITY.md` and `docs/INTEGRITY.md`.
- Test fixtures: an English DSA lecture PDF (15 pages) and Chinese TCP notes.

- Examples: `examples/dsa-cram` (English PDF, exam cram) and `examples/net-quickstart` (Chinese notes, quick start), each with input, conversation, outputs and screenshots; `examples/os-scheduling` now documented as the long-term example with a conversation and screenshots.
- README rewritten in English with `README.zh-CN.md`; demo GIF, logo and 1280×640 social preview (`docs/brand/`, with design notes and the recording script).

- PDF / Word export rules: `SKILL.md` step 7 and `references/export.md` now require `export_notes.py` for every PDF and Word file (no general document skills, pandoc or hand-written converters), define how export-ready Markdown is written, and require looking at page previews before sending.
- `export_notes.py --lint-only` and automatic `LAYOUT:` warnings (too many table columns, long cells or code lines, several titles, raw HTML, chat lines left in the notes); `--preview DIR` renders the first pages of the PDF and Word file to PNG.

- Notebook PDF / Word style (default, `--style notebook`; `--style plain` keeps the old look): paper background with a dot grid and soft corner shapes, a centred title per `##` section on its own page, one numbered card per `###` point with its page as a tag, dashed example boxes and coloured self-test / answer / pitfall boxes, a highlighter stroke under bold key words. Same layout in Chrome PDF, the reportlab fallback and Word.
- Handwriting-style font: LXGW WenKai (霞鹜文楷) when installed, otherwise Kai (楷体); never downloaded. `--font FILE` embeds a font the user points to.
- Lint: warns when a section is a wall of paragraphs instead of `###` points. Examples rewritten as point cards.

### Fixed (export layout, found by a stress test)
- Table columns were equal width, so short columns split words ("O(n^2)", "稳定") while long text was squeezed; widths now follow the content (PDF via reportlab and Word).
- A `##` heading could be cut in half at the foot of a page (Chrome PDF); headings and labels such as "答案" now stay with the next block in all three engines.
- reportlab PDF: long code lines ran off the page, and nested lists continued the parent's numbering.
- Long words and URLs could overflow table cells and paragraphs.

### Fixed (found by the evals, see `evals/REPORT.md`)
- English exam keywords matched inside other words ("exam" in "example").
- Cram plans could keep a point but silently drop its prerequisite; missing prerequisites are now named in the row.
- Long-term plans mixed chapters; ties now follow the course order.
- The mock test and final review ignored `--per-day`; plans could spill into a day the user does not have.
- English plans used Chinese punctuation in several places; supplement marker casing was inconsistent.
- `SKILL.md` conflicted with `modes.md` about the overview for quick start, and did not say whether to wait for diagnosis answers.
- The PDF export message suggested an online Mermaid renderer.
- Comparison tables: the "Source" header wrapped one character per line in Chinese.

### Student trial
- _Pending._ A trial with 2–3 students using their own course material will be recorded here: who (course and year only, no names), which route, what helped, what confused them, and what was changed.

## [0.0.x] Development stages 2–5

See `docs/PROGRESS.md` for the stage-by-stage log (extraction, knowledge map, priority list, three routes, visual templates, PDF/Word export).
