# Good first issue drafts

To be created on GitHub with the labels `good first issue` and `help wanted`. Each one is small, self-contained and has a clear "done" check.

---

## 1. Subject pack: compilers (lexing, parsing, code generation)

`skills/ezstudy/references/cs-topics/` covers DSA, OS, networking, databases, architecture and OOP/SE. Add one for compilers.

**What to do**
- Add `skills/ezstudy/references/cs-topics/compilers.md`, following the structure of the existing files (for example `os.md`): which visual template suits which topic (token streams, parse trees, FIRST/FOLLOW tables, three-address code), common exam question types and common mistakes.
- Only write content you can source from an open textbook or your own understanding; do not paste course slides.
- Add a row for it in `cs-topics/README.md`.

**Done when** the file follows the existing structure, `python -m unittest discover -s tests` passes and `skills-ref` reports no errors.

---

## 2. Translate the example conversations into the other language

`examples/dsa-cram/conversation.md` is English and `examples/net-quickstart/conversation.md` is Chinese. Add `conversation.zh-CN.md` / `conversation.en.md` next to them.

**Done when** each translation keeps every page citation and supplement marker exactly as in the original, and the example README links to it.

---

## 3. New visual template: complexity comparison chart

Students often need to compare growth rates (O(1), O(log n), O(n), O(n log n), O(n²)). Add a self-contained HTML template under `skills/ezstudy/assets/templates/` that plots chosen complexities for n = 1…N, prints cleanly on A4 and uses the calm palette in `docs/DESIGN.md`.

**Done when** the page works offline (no CDN), has a print stylesheet, has a test in `tests/test_templates.py` like the other templates, and the curves are computed, not hand-drawn.

---

## 4. Lint rule: warn about headings that are only a page number

`export_notes.py --lint-only` warns about layout problems. Add a warning for a `###` heading whose text is only a citation (for example `### p.4`), since it prints as an empty card title.

**Done when** the warning appears for that case, not for `### Turnaround time · p.4`, and a test in `ExportLayoutTest` covers both.
