# PDF and Word export

After producing study notes, ask once: "Do you want these notes as a PDF, a Word file, or both?" Do not ask again in the same session unless new notes are made.

## Contents
- The one rule
- 1. Write export-ready Markdown
- 2. Export
- 3. Check the preview, then send
- The look (for reference)
- Fallback: the script cannot run
- Without code execution

## The one rule

**Every PDF and Word file comes from `scripts/export_notes.py`.** Do not make them any other way: not with a general PDF or Word skill, pandoc, LibreOffice, python-docx or reportlab code you write yourself, HTML-to-PDF tools, or by printing the chat. Those ignore this layout and are what produces overlapping text, squashed tables, glaring backgrounds and unreadable pages. If a general document skill is also available, this rule wins for EzStudy notes.

## 1. Write export-ready Markdown

The exported layout is only as good as the Markdown. Follow these rules; the script checks most of them and prints `LAYOUT:` warnings.

| Element | Rule |
|---|---|
| Content | Only the notes. Leave out chat lines: the export question, "let me know if…", replies to the user. |
| Title | Exactly one `# ` heading, at the top: the course or topic and the route, e.g. `# CPU scheduling · exam cram notes`. |
| Sections | `##` for sections (each starts a new page under a big centred title). Nothing deeper than `###`: `####` prints like body text. |
| Points (cards) | Under each `##`, one `### Point · p.N` per knowledge point, followed by the four point-card lines (`- Keywords:` / `- Example:` / `- Exam cues:` / `- Self-test:`, or `关键词：` `例子：` `题眼：` `自测：`) and its answer in `<details>` ([point-cards.md](point-cards.md)). Each becomes a numbered card with the page as a small tag and the lines as a labelled column. Other bullet points are allowed under the four lines. A short bold line such as `**Turnaround time** · p.2` opens a card the same way; `**Term**: definition` stays a normal line. |
| Examples and boxes | Start a `###` with `Example` / `例题` / `例子` for a worked example (dashed box), `Self-test` / `自测` (blue box), `Answers` / `答案` (green box), `Pitfall` / `易错` / `Summary` / `小结` (orange box). Put the example's table, code or steps inside it. |
| Order | Overview first, under the `#` title (route, what was read, the inferred-priorities line), then the content in study order, then self-test and answers. Never repeat the same table twice. |
| Paragraphs | Only for the overview and a one-line lead-in to a table or diagram. Short: 1–4 sentences. A blank line between blocks. |
| Lists | Up to two levels (indent the second level by 3 spaces). Do not mix a numbered and a bulleted list without a blank line between them. |
| Tables | 6 columns or fewer. Cells are short (a phrase, a formula, `p.N`); put explanations below the table. First column names the row. Put the source in the last column. Split a wide table into two, or turn it into a list. |
| Code | Fenced with a language (```` ```python ````). Lines under 88 characters. Only the lines that matter. |
| Diagrams | ```` ```mermaid ```` blocks or PNG files. One diagram per idea, labels under about 30 characters. Reference images by relative path: `![Knowledge map](knowledge-map.png)`. |
| Answers | A card's answer: `<details><summary>Answers</summary> … </details>` after the card or its example box; in the PDF and Word file it moves to the end of the `##` section, numbered like the card. A `### Self-test` box's answers: a `### Answers` / `### 答案` box right after it (stays in place). |
| Exam cue index | The last `##` section: a table from question words to point and example ([point-cards.md](point-cards.md)). |
| Citations | Keep `p.N` and the supplement marker `补充·待核实` / `Supplement · verify` in the text. |
| Not allowed | Raw HTML other than `<details>`/`<summary>`/`<br>`, colored text, emoji as bullets, horizontal rules between every section, ASCII-art diagrams, screenshots of text. |

Check the Markdown before exporting:

```bash
python scripts/export_notes.py notes.md --lint-only
```

## 2. Export

```bash
python scripts/export_notes.py notes.md --pdf notes.pdf --docx notes.docx \
  --course "Operating Systems · ch. 5" --preview preview/
```

- **Style**: `--style notebook` (default) is the paper-notebook look described below. `--style plain` is a plain white document; use it only when the user asks for something plain or formal.
- **Font**: a handwriting-style font that is already on the user's computer: LXGW WenKai (霞鹜文楷, free, OFL) if installed, otherwise Kai (楷体: KaiTi on Windows, Kaiti SC on macOS). The script never downloads fonts. `--font path/to/font.ttf` uses a font file the user points to (embedded in the PDF). If the user wants the nicer font, tell them they can install LXGW WenKai themselves from its GitHub releases page; do not download it for them.
- **PDF engine**: headless Chrome/Chromium/Edge when installed (best typography, footer with course and "page / total"), otherwise reportlab (same layout, simpler shapes). If neither exists, the script writes a print-ready HTML file; tell the user to open it and print to PDF. `--engine` forces one.
- **Word**: written directly as .docx with the same structure: cream page colour, centred section titles on new pages, cards as one-cell tables, the same handwriting font. Word shows the page colour on screen; it prints only when "Print background colors" is on.
- **Tables**: column widths follow the content, so short columns (`O(n)`, `Yes`, `p.3`) stay narrow and words are not split.
- **Mermaid**: rendered to PNG when mermaid-cli is available (`mmdc` on PATH, or the full command in `EZSTUDY_MMDC`). Otherwise the diagram stays as a code block and the script prints a note; tell the user.
- **HTML pages** from the other scripts (knowledge map, steps, traces, cheat sheet) have their own print stylesheets; print those from the browser, do not convert them.

## 3. Check the preview, then send

`--preview DIR` renders the first pages of the PDF (and of the Word file, when LibreOffice is installed) to PNG. **Look at every preview image before sending.** Fix the Markdown and export again if you see:

- text overlapping other text or images, or running off the page;
- a table column so narrow that words break letter by letter;
- a code line cut off at the right edge;
- a heading alone at the bottom of a page, or an empty page;
- a diagram still shown as Mermaid code (say so, or render it);
- a section that is a wall of paragraphs instead of cards (rewrite it as `###` points with bullets);
- a card that holds only one short line (merge it into the card above).

If no preview can be made (no `pdftoppm`), say that the layout was not checked visually.

Then attach the files and say which PDF engine was used and anything kept as code.

## The look (for reference)

The script applies this; you do not set it by hand. Default style "notebook" (paper notebook):

- Page: warm paper `#fbf6ee` with a faint dot grid and three soft corner shapes (peach top right, blue bottom left, green bottom right). Nothing saturated, no gradients behind text.
- Title page: small grey course line, the `#` title centred at 27 pt, a short peach bar `#f6c89f` under it, then the overview.
- Each `##` section starts a new page with the same centred title (22 pt) and bar.
- Cards: white at 84 %, rounded corners, a soft shadow; a blue number dot `#3b7dd8`, the point's title at 13.5 pt and the page as a grey tag on the right. The point-card lines sit in a labelled column (labels in grey, 19 mm wide): keywords as pale blue tags, exam cues on a pale tint `#fbf3e2`, the self-test in blue followed by three boxes to tick (Got it / Unsure / No idea).
- Boxes: example `#fff8ec` with a dashed blue border; self-test `#f1f6fd`; answers `#f2f7ec` with a green title; pitfall / summary `#fdf1e7` with an orange title.
- Text `#2b2a28`, body 11.5 pt with line height 1.75, handwriting-style font (see Font above). Letters 0.045 em apart in Chinese text (0.01 em in English), headings and code not spaced; Chinese paragraphs justified. Bold key words get a soft highlighter stroke underneath. These follow the user's choice of sample "B" (2026-12) and the reading research in pedagogy.md: comfortable, not decorated.
- Tables: header in grey, thin lines between rows, no vertical lines, rows never split. Code 9 pt monospace on a light beige block.
- Supplement markers on a pale yellow tint `#fff1c9` in `#8a5a00`.
- Footer: course name on the left, "page / total" on the right, 8.5 pt grey.

Style "plain": white page, Inter / Microsoft YaHei, `##` with a small accent bar, no cards.

## Fallback: the script cannot run

If code execution works but the script fails (missing Python feature, crash), report the error and try `--engine reportlab`, then `--html notes.html` (open in a browser, print to PDF). Do not switch to another document tool.

If you have no way to run Python at all but another tool can create documents, you may use it only if it lets you apply the structure and colours in "The look" above, and you still check the result visually. Otherwise use the next section.

## Without code execution

Give the notes as clean Markdown that follows the authoring rules above, and tell the user: paste into Word, or open in a Markdown editor (Typora, Obsidian, VS Code) and export to PDF. Keep page citations and supplement markers in the text.
