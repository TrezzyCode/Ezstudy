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
| Sections | `##` for sections, `###` for sub-sections. Nothing deeper: `####` prints like body text. |
| Order | Overview first (route, what was read, the inferred-priorities line), then the content in study order, then self-test and answers. Never repeat the same table twice. |
| Paragraphs | Short: 1–4 sentences. One idea each. A blank line between blocks. |
| Lists | Up to two levels (indent the second level by 3 spaces). Do not mix a numbered and a bulleted list without a blank line between them. |
| Tables | 6 columns or fewer. Cells are short (a phrase, a formula, `p.N`); put explanations below the table. First column names the row. Put the source in the last column. Split a wide table into two, or turn it into a list. |
| Code | Fenced with a language (```` ```python ````). Lines under 88 characters. Only the lines that matter. |
| Diagrams | ```` ```mermaid ```` blocks or PNG files. One diagram per idea, labels under about 30 characters. Reference images by relative path: `![Knowledge map](knowledge-map.png)`. |
| Answers | Put self-test answers in `<details><summary>Answers</summary> … </details>`; they print under a bold "Answers" label. |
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

- **PDF engine**: headless Chrome/Chromium/Edge when installed (best typography, footer with course and "page / total"), otherwise reportlab. If neither exists, the script writes a print-ready HTML file; tell the user to open it and print to PDF. `--engine` forces one.
- **Word**: written directly as .docx with the same styles (Calibri, Microsoft YaHei for Chinese; Word substitutes similar fonts where these are missing).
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
- anything with a colored page background.

If no preview can be made (no `pdftoppm`), say that the layout was not checked visually.

Then attach the files and say which PDF engine was used and anything kept as code.

## The look (for reference)

The script applies this; you do not set it by hand.

- Calm and easy on the eyes: white page, near-black text `#1f1e1c`, one muted accent `#0b6bcb`. No saturated fills, gradients or colored page backgrounds.
- A4, margins 20 mm, body 10.5 pt with line height about 1.5, tables 9.5 pt, code 8.8 pt monospace on `#f6f5f4`.
- Title 20 pt with a thin accent rule below; `##` headings 14 pt with a small accent bar on the left; `###` 11.5 pt.
- Tables: header row on `#f6f5f4` in grey `#615d59`, thin `#e5e2de` lines between rows, no vertical lines, header repeated on each page, rows never split across pages.
- Supplement markers on a pale yellow tint `#fff6dc` in `#8a5a00`.
- Footer: course name on the left, page number on the right, 8 pt grey `#a39e98`.

## Fallback: the script cannot run

If code execution works but the script fails (missing Python feature, crash), report the error and try `--engine reportlab`, then `--html notes.html` (open in a browser, print to PDF). Do not switch to another document tool.

If you have no way to run Python at all but another tool can create documents, you may use it only if it lets you apply **every** item in "The look" above, and you still check the result visually. Otherwise use the next section.

## Without code execution

Give the notes as clean Markdown that follows the authoring rules above, and tell the user: paste into Word, or open in a Markdown editor (Typora, Obsidian, VS Code) and export to PDF. Keep page citations and supplement markers in the text.
