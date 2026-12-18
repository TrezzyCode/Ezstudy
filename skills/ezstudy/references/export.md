# PDF and Word export

After producing study notes, ask once: "Do you want these notes as a PDF, a Word file, or both?" Do not ask again in the same session unless new notes are made.

## Look

Both formats follow the EzStudy design tokens (`docs/DESIGN.md` in the repository):

- Calm and easy on the eyes: warm white and grey neutrals, near-black text, one muted accent (`#0b6bcb`). No saturated fills, no gradients, no colored page backgrounds.
- Importance uses tinted labels, never large colored blocks: high `#b54708` on `#fdf1e7`, medium `#0b6bcb` on `#eef5fc`, low `#615d59` on `#f1f0ee`.
- Body 10.5–11 pt, line height about 1.5, generous margins (2 cm or more).
- PDF only, a light touch of design: a thin accent rule under the title, the course name and page number in the footer, section headings with a small accent marker.
- Keep page citations (`p.N`) and supplement markers in the exported text.

## How

```bash
python scripts/export_notes.py notes.md --pdf notes.pdf --docx notes.docx --course "Operating Systems · ch. 5"
```

- **Input**: the Markdown notes you wrote (headings, lists, tables, code, quotes, local images, Mermaid blocks). Collapsible `<details>` answers are printed as a bold "Answers" label followed by the content.
- **PDF engine**: headless Chrome/Chromium/Edge when installed (best typography, footer with course and "page / total"), otherwise reportlab. If neither exists, the script writes a print-ready HTML file; tell the user to open it and print to PDF. `--engine` forces one.
- **Word**: written directly as .docx (standard library). Uses Calibri with Microsoft YaHei for Chinese, so it looks right on Windows and macOS with Office installed; Word substitutes similar fonts elsewhere.
- **Mermaid**: rendered to PNG when mermaid-cli is available (`mmdc` on PATH, or the full command in the `EZSTUDY_MMDC` environment variable). Otherwise the diagram stays as a code block and the script prints a note; tell the user.
- **HTML pages** from the other scripts (knowledge map, steps, traces, cheat sheet) have their own print stylesheets; print those from the browser instead.
- After exporting, attach the files and say which engine was used and anything that was kept as code.

## Without code execution

Give the notes as clean Markdown and tell the user: paste into Word, or open in a Markdown editor (Typora, Obsidian, VS Code) and export to PDF. Keep page citations and supplement markers in the text.
