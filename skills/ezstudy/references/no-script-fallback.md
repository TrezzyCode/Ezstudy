# Without scripts

The whole workflow works without running code. Scripts only make reading and checking faster.

## Reading the material

| Input | What to do |
|---|---|
| PDF attachment | Read it directly. Up to 100 pages, charts and images are read too; past 100 pages only text. Cite the PDF page numbers. |
| PPTX attachment | Chat cannot read PPTX. Ask: "Please export the slides to PDF (File → Save as PDF) or paste the slide text with slide numbers." Continue with whatever is available. |
| Photos of slides | Read them; cite as "photo 1", "photo 2" unless a slide number is visible. |
| Pasted text | Ask the user to keep slide or page numbers, e.g. a line `--- p.3 ---` before each page. Without numbers, cite "pasted text" and say page numbers are missing. |
| A goal only | Build the tree from general knowledge; every point is a supplement. Say so at the top. |

## Pages that cannot be read

Scanned pages and slides whose text sits in an image have no extractable text.

- With scripts, `extract_slides.py` saves them as images in `ezstudy-out/unread-pages/` (and runs OCR when Tesseract is installed). Look at the images and read them yourself; cite them like any page, and say the text came from the image.
- Without scripts, look at the page in the attachment if it is a PDF of 100 pages or fewer.
- If neither works, list the page numbers to the user and ask what is on them. Never guess.

A message for the user, adapted to the language:

> I could not read pages 8 and 12 (they look like images). If they matter, paste their text or send a screenshot.

## Pasting text

Ask for this format so page citations still work:

```
--- p.1 ---
Title
Bullet points…
--- p.2 ---
…
```

Without scripts, read the markers directly. With scripts, save the text as a `.md` file and run `extract_slides.py` on it: it splits pages on `--- p.N ---` (or `<!-- page N -->`) lines.

## Checking without the script

Do by hand what `knowledge_map.py` checks:

- every `depends_on` id exists and there is no cycle;
- every cited page exists and was readable;
- every point without a page is marked as a supplement.

## Visuals

Write Mermaid directly from [visual-templates.md](visual-templates.md). If Mermaid does not render, give the same content as a Markdown table: columns topic, point, pages, importance, learn first.
