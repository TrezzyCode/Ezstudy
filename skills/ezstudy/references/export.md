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

> v0.1 draft. A bundled export script arrives in a later stage. Until then:

- **PDF**: the HTML pages EzStudy writes have a print stylesheet; print them to PDF (in a browser, or headless Chrome when available: `--headless --print-to-pdf`).
- **Word**: build the .docx with the environment's document tools (python-docx, or the docx skill where installed), using the tokens above.
