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

## Checking without the script

Do by hand what `knowledge_map.py` checks:

- every `depends_on` id exists and there is no cycle;
- every cited page exists and was readable;
- every point without a page is marked as a supplement.

## Visuals

Write Mermaid directly from [visual-templates.md](visual-templates.md). If Mermaid does not render, give the same content as a Markdown table: columns topic, point, pages, importance, learn first.
