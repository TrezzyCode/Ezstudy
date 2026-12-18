# Changelog

All notable changes to this project are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Quality and integrity rules in `SKILL.md` and `references/quality-and-integrity.md`: cite every point, mark supplements, verify technical content by running it, fit the output to the time left, switch to guided help for live quizzes and graded work.
- Evaluation set (`evals/`): 9 cases across algorithms, OS, networking and databases; long slides, short notes and one-line goals; 3 weeks, 3 days and 3 hours; plus two integrity cases and one negative trigger. `evals/check.py` runs the automatic checks. Report: `evals/REPORT.md`.
- `SECURITY.md` and `docs/INTEGRITY.md`.
- Test fixtures: an English DSA lecture PDF (15 pages) and Chinese TCP notes.

- Examples: `examples/dsa-cram` (English PDF, exam cram) and `examples/net-quickstart` (Chinese notes, quick start), each with input, conversation, outputs and screenshots; `examples/os-scheduling` now documented as the long-term example with a conversation and screenshots.
- README rewritten in English with `README.zh-CN.md`; demo GIF, logo and 1280×640 social preview (`docs/brand/`, with design notes and the recording script).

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
