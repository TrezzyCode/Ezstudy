#!/usr/bin/env python3
"""Export EzStudy Markdown notes to a calm, readable PDF and/or Word file.

  export_notes.py notes.md --pdf notes.pdf --docx notes.docx [--title T] [--course C]
                  [--engine auto|chrome|reportlab] [--html notes-print.html]

Supports headings, paragraphs, bold/italic/code/links, bullet and numbered lists (two
levels), tables, code blocks, quotes, rules, local images and Mermaid blocks (rendered to
PNG when mermaid-cli is available: `mmdc` on PATH or the EZSTUDY_MMDC command; otherwise
kept as code with a note).

PDF: headless Chrome or Chromium when installed, else reportlab, else an HTML file to
print from a browser. Word: written directly as .docx with the standard library.
Look: docs/DESIGN.md (warm neutrals, one blue accent, PDF has a thin title rule,
heading markers and a footer with the course name and page number).
"""
from __future__ import annotations

import argparse
import base64
import html
import os
import re
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path

# Design tokens (docs/DESIGN.md)
C = {"text": "1F1E1C", "muted": "615D59", "faint": "A39E98", "line": "E5E2DE", "surface": "F6F5F4",
     "accent": "0B6BCB", "warn": "8A5A00", "warn_bg": "FFF6DC"}
SUPP_RE = re.compile(r"(补充\s*[·・]\s*待核实|Supplement\s*·\s*verify)")
MAX_IMG_CM = 16.0

# ===================================================================== Markdown

Run = tuple  # (text, frozenset(styles), href | None)


def parse_inline(text: str) -> list[Run]:
    """Split a line into styled runs: **bold**, *italic*, _italic_, `code`, [text](url)."""
    runs: list[Run] = []
    pat = re.compile(r"(`[^`]+`)|(\*\*.+?\*\*)|(__.+?__)|(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])"
                     r"|(?<![\w_])_(?!\s)(.+?)(?<!\s)_(?![\w_])|\[([^\]]+)\]\(([^)\s]+)\)")

    def walk(s: str, styles: frozenset, href):
        pos = 0
        for m in pat.finditer(s):
            if m.start() > pos:
                runs.append((s[pos:m.start()], styles, href))
            tok = m.group(0)
            if m.group(1):
                runs.append((tok[1:-1], styles | {"code"}, href))
            elif m.group(2) or m.group(3):
                walk(tok[2:-2], styles | {"b"}, href)
            elif m.group(4) is not None:
                walk(m.group(4), styles | {"i"}, href)
            elif m.group(5) is not None:
                walk(m.group(5), styles | {"i"}, href)
            else:
                walk(m.group(6), styles, m.group(7))
            pos = m.end()
        if pos < len(s):
            runs.append((s[pos:], styles, href))

    walk(text, frozenset(), None)
    return [r for r in runs if r[0]]


def parse_markdown(src: str, base: Path) -> list[tuple]:
    lines = src.replace("\r\n", "\n").split("\n")
    blocks: list[tuple] = []
    i, para = 0, []

    def flush():
        if para:
            blocks.append(("p", parse_inline(" ".join(x.strip() for x in para))))
            para.clear()

    def is_table_sep(s: str) -> bool:
        return bool(re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$", s))

    def cells(s: str) -> list[str]:
        s = s.strip()
        s = s[1:] if s.startswith("|") else s
        s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
        return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]

    while i < len(lines):
        line = lines[i]
        fence = re.match(r"^\s*(`{3,}|~{3,})\s*([\w+-]*)", line)
        if fence:
            flush()
            mark, lang, body = fence.group(1), fence.group(2).lower(), []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(mark):
                body.append(lines[i])
                i += 1
            i += 1
            blocks.append(("mermaid", "\n".join(body)) if lang == "mermaid" else ("code", lang, "\n".join(body)))
            continue
        if not line.strip():
            flush()
            i += 1
            continue
        tag = re.match(r"^\s*<(/?)(details|summary)[^>]*>(.*?)(?:</summary>)?\s*$", line, re.I)
        if tag:
            # Collapsible answers in chat notes: print the summary as a bold label, drop the tags.
            flush()
            label = re.sub(r"</?summary[^>]*>", "", tag.group(3), flags=re.I).strip()
            if label:
                blocks.append(("p", [(label, frozenset({"b"}), None)]))
            i += 1
            continue
        h = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if h:
            flush()
            blocks.append(("h", len(h.group(1)), parse_inline(h.group(2))))
            i += 1
            continue
        if re.match(r"^\s*([-*_])(\s*\1){2,}\s*$", line):
            flush()
            blocks.append(("hr",))
            i += 1
            continue
        img = re.match(r"^\s*!\[([^\]]*)\]\(([^)\s]+)\)\s*$", line)
        if img:
            flush()
            blocks.append(("img", (base / img.group(2)).resolve(), img.group(1)))
            i += 1
            continue
        if "|" in line and i + 1 < len(lines) and is_table_sep(lines[i + 1]):
            flush()
            head = [parse_inline(c) for c in cells(line)]
            rows, i = [], i + 2
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                row = [parse_inline(c) for c in cells(lines[i])]
                row += [[]] * (len(head) - len(row))
                rows.append(row[:len(head)])
                i += 1
            blocks.append(("table", head, rows))
            continue
        if line.lstrip().startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                quote.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            paras = [p for p in re.split(r"\n\s*\n", "\n".join(quote)) if p.strip()]
            blocks.append(("quote", [parse_inline(" ".join(x.strip() for x in p.splitlines())) for p in paras]))
            continue
        li = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", line)
        if li:
            flush()
            ordered = li.group(2)[0].isdigit()
            items = []
            while i < len(lines):
                m = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", lines[i])
                if m:
                    level = 1 if len(m.group(1).expandtabs(4)) >= 2 else 0
                    if level == 0 and m.group(2)[0].isdigit() != ordered:
                        break                                     # a different kind of list starts
                    items.append([level, m.group(2)[0].isdigit(), m.group(3)])
                    i += 1
                elif lines[i].strip() and lines[i].startswith((" ", "\t")) and items:
                    items[-1][2] += " " + lines[i].strip()      # continuation line
                    i += 1
                else:
                    break
            blocks.append(("ol" if ordered else "ul", [(lv, o, parse_inline(t)) for lv, o, t in items]))
            continue
        para.append(line)
        i += 1
    flush()
    return mark_fields(blocks)


# ---- point fields: "关键词：… / 例子：… / 题眼：… / 自测：…" lines under a card print as a labelled grid

FIELD_RE = [
    ("kw", re.compile(r"^\s*(关键词|关键字|Keywords?|Key ?words?)\s*[:：]\s*", re.I)),
    # Key sentences: the slide's own sentence, trimmed to its key words (in bold) and the words that go with them,
    # one per sub-item; a translation may follow each sentence as the next sub-item.
    ("pts", re.compile(r"^\s*(要点|关键句|Key points?|Key sentences?)\s*[:：]\s*", re.I)),
    ("ex", re.compile(r"^\s*(例子|举例|Example)\s*[:：]\s*", re.I)),
    ("cue", re.compile(r"^\s*(题眼|Exam cues?|Question cues?|Cues?)\s*[:：]\s*", re.I)),
    ("test", re.compile(r"^\s*(自测|Self-test|Self test|Check)\s*[:：]\s*", re.I)),
]
KW_SPLIT = re.compile(r"\s*[·・、]\s*|\s*[,，;；]\s*")
CONFIDENCE = {"zh": ("会", "不确定", "不会"), "en": ("Got it", "Unsure", "No idea")}


def strip_prefix(runs: list[Run], n: int) -> list[Run]:
    """Drop the first n characters of a run list."""
    out = []
    for t, st, h in runs:
        if n >= len(t):
            n -= len(t)
            continue
        out.append((t[n:], st, h))
        n = 0
    return out


def field_of(runs: list[Run]) -> tuple[str, str, list[Run]] | None:
    """("kw", "关键词", value runs) when a list item starts with a field label."""
    text = plain(runs)
    for key, rx in FIELD_RE:
        m = rx.match(text)
        if m:
            return key, m.group(1), strip_prefix(runs, m.end())
    return None


def zh_line(runs: list[Run]) -> bool:
    """A line that is mostly Chinese (a translation under an English sentence)."""
    t = plain(runs)
    cjk = sum("\u4e00" <= ch <= "\u9fff" for ch in t)
    return cjk > 0 and cjk * 2 >= sum(ch.isascii() and ch.isalpha() for ch in t)


def bold_terms(runs: list[Run]) -> list[str]:
    return [t.strip() for t, st, _ in runs if "b" in st and t.strip()]


def keywords(runs: list[Run]) -> list[str]:
    return [k for k in KW_SPLIT.split(plain(runs).strip()) if k]


def is_cjk(s: str) -> bool:
    return any("\u4e00" <= ch <= "\u9fff" for ch in s)


def mark_fields(blocks: list[tuple]) -> list[tuple]:
    """Turn runs of field items in a bullet list into ("fields", [(key, label, value runs, sub-item runs)]).
    Other items stay a normal list, in order."""
    out: list[tuple] = []
    for b in blocks:
        if b[0] != "ul" or not any(lv == 0 and field_of(r) for lv, _, r in b[1]):
            out.append(b)
            continue
        cur_kind, cur = None, []
        for lv, ordered, runs in b[1]:
            f = field_of(runs) if lv == 0 else None
            if lv == 1 and cur_kind == "fields" and cur:
                cur[-1][3].append(runs)               # a sub-point under a field line
                continue
            kind = "fields" if f else "ul"
            if kind != cur_kind and cur:
                out.append(("fields", cur) if cur_kind == "fields" else ("ul", cur))
                cur = []
            cur_kind = kind
            cur.append((f[0], f[1], f[2], []) if f else (lv, ordered, runs))
        if cur:
            out.append(("fields", cur) if cur_kind == "fields" else ("ul", cur))
    return out


def is_label(runs: list[Run]) -> bool:
    """A short paragraph that introduces what follows ("**Answers**", "Self-test:"):
    it must stay on the same page as the next block."""
    text = plain(runs).strip()
    if not text or len(text) > 40:
        return False
    return all("b" in sty for t, sty, _ in runs if t.strip()) or text.endswith((":", "："))


def plain(runs: list[Run]) -> str:
    return "".join(r[0] for r in runs)


# ===================================================================== Mermaid

def render_mermaid(blocks: list[tuple], workdir: Path) -> tuple[list[tuple], list[str]]:
    """Replace mermaid blocks with PNG images when mermaid-cli is available."""
    notes = []
    cmd = os.environ.get("EZSTUDY_MMDC")
    prefix = shlex.split(cmd) if cmd else ([shutil.which("mmdc")] if shutil.which("mmdc") else None)
    out = []
    for n, b in enumerate(blocks):
        if b[0] != "mermaid":
            out.append(b)
            continue
        png = workdir / f"diagram-{n}.png"
        ok = False
        if prefix:
            src = workdir / f"diagram-{n}.mmd"
            src.write_text(b[1], encoding="utf-8")
            try:
                r = subprocess.run(prefix + ["-i", str(src), "-o", str(png), "-b", "white", "-s", "2"],
                                   capture_output=True, text=True, timeout=90)
                ok = r.returncode == 0 and png.exists()
            except (OSError, subprocess.TimeoutExpired):
                ok = False
        if ok:
            out.append(("img", png, "diagram"))
        else:
            out.append(("code", "mermaid", b[1]))
            notes.append("mermaid")
    if notes:
        notes = [f"{len(notes)} Mermaid diagram(s) kept as code: mermaid-cli (mmdc) is not available. "
                 "They still render in chat and in the HTML pages."]
    return out, notes


def text_width(s: str) -> int:
    """Display width: CJK and full-width characters count as 2."""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in s)


# A "word" for column sizing: a formula such as O(n log n) counts as one word.
WORD_RE = re.compile(r"[^\s/、，,(]*\([^)]*\)[^\s/、，,]*|[^\s/、，,]+")


def col_weights(head: list, rows: list, avail: int = 88) -> list[float]:
    """Relative column widths from content. Each column first gets its longest unbreakable
    word (so "O(n^2)" or "稳定" never splits mid-word), then the rest of the line is shared
    in proportion to how much longer text each column holds. `avail` is the line width in
    characters (CJK count as 2)."""
    n = len(head)
    need, pref = [], []
    for j in range(n):
        col = [plain(head[j])] + [plain(r[j]) if j < len(r) else "" for r in rows]
        # CJK text may break between any two characters, so a CJK run only needs room
        # for about 4 of them; a Latin word or formula must fit whole (up to 16).
        word = max((min(text_width(w), 8) if text_width(w) > len(w) else min(len(w), 16)
                    for c in col for w in WORD_RE.findall(c)), default=1)
        need.append(max(word, 3) + 2)          # + cell padding
        pref.append(max(min(max(text_width(c) for c in col), 60), need[-1]))
    room = avail - sum(need)
    if room <= 0:
        widths = need
    else:
        extra = [p - m for p, m in zip(pref, need)]
        total_extra = sum(extra) or 1
        widths = [m + room * e / total_extra for m, e in zip(need, extra)]
    total = sum(widths)
    return [w / total for w in widths]


LINT_LIMITS = {"table_cols": 6, "cell_chars": 90, "code_line": 88, "heading_depth": 3, "loose_paragraphs": 3}


def lint_markdown(src: str, blocks: list[tuple]) -> list[str]:
    """Problems that make exported pages hard to read. Fix the notes, then export."""
    out = []
    for b in blocks:
        if b[0] == "table":
            head, rows = b[1], b[2]
            name = plain(head[0])[:20] or "table"
            if len(head) > LINT_LIMITS["table_cols"]:
                out.append(f"table '{name}' has {len(head)} columns; keep tables to {LINT_LIMITS['table_cols']} "
                           "or fewer (split it, or turn it into a list)")
            long_cells = [plain(c) for r in rows for c in r if text_width(plain(c)) > LINT_LIMITS["cell_chars"] * 2]
            if long_cells:
                out.append(f"table '{name}' has {len(long_cells)} cell(s) longer than about "
                           f"{LINT_LIMITS['cell_chars']} characters; move long text below the table")
        elif b[0] == "code":
            longest = max((len(line) for line in b[2].split("\n")), default=0)
            if longest > LINT_LIMITS["code_line"]:
                out.append(f"code block has a {longest}-character line; break lines at about "
                           f"{LINT_LIMITS['code_line']} characters")
        elif b[0] == "h" and b[1] == 3:
            title, page = card_head(b)
            if page and not plain(title).strip():
                out.append(f"heading '### {page}' has no card title. Add a topic before the citation.")
        elif b[0] == "h" and b[1] > LINT_LIMITS["heading_depth"] + 1:
            out.append(f"heading level {b[1]} ('{plain(b[2])[:30]}'); use # to ###, deeper levels print like body text")
        elif b[0] == "img" and not Path(b[1]).exists():
            out.append(f"image not found: {b[1]}")
        elif b[0] == "p":
            text = plain(b[1])
            if re.search(r"PDF", text) and re.search(r"Word", text) and re.search(r"[?？]", text):
                out.append("the export question is in the notes; the file should hold only the notes, "
                           "not chat lines")
    # Notebook look: each ## section should be points in cards, not a wall of paragraphs.
    sec_name, loose = None, 0
    for item in notebook_layout(blocks):
        if item[0] == "sec":
            sec_name, loose = plain(item[1])[:30], 0
        elif item[0] == "box":
            sec_name = None
        elif item[0] == "block" and item[1][0] == "p" and sec_name:
            loose += 1
            if loose == LINT_LIMITS["loose_paragraphs"]:
                out.append(f"section '{sec_name}' has {loose}+ paragraphs and no ### points; split it into "
                           "'### Point · p.N' cards with bullet points")
    # Point cards written with field lines: 3-5 keywords, and a self-test question to recall before reading on.
    for item in notebook_layout(blocks):
        if item[0] != "box" or item[1] != "card":
            continue
        rows = [r for b in item[5] if b[0] == "fields" for r in b[1]]
        if not rows:
            continue
        name = plain(item[3])[:30]
        kws = [k for key, _, value, _ in rows if key == "kw" for k in keywords(value)]
        if any(key == "pts" for key, _, _, _ in rows):
            # Key sentences carry their key words in bold instead of a Keywords line.
            if not [t for key, _, value, subs in rows if key == "pts" for r in [value] + subs for t in bold_terms(r)]:
                out.append(f"card '{name}' has key sentences with no **bold** key words; bold 1 to 3 per sentence")
        elif len(kws) < 3:
            out.append(f"card '{name}' has {len(kws)} keyword(s); give 3 to 5 (关键词 / Keywords line)")
        elif len(kws) > 5:
            out.append(f"card '{name}' has {len(kws)} keywords; keep 3 to 5 so they can be taken in at a glance")
        if not any(key == "test" for key, _, _, _ in rows):
            out.append(f"card '{name}' has no self-test line (自测 / Self-test); add one question to recall it")
    h1 = sum(1 for b in blocks if b[0] == "h" and b[1] == 1)
    if h1 != 1:
        out.append(f"{h1} top-level '# ' headings; use exactly one (the document title)")
    for tag in sorted(set(re.findall(r"<(?!/?(?:details|summary|br)\b)([a-zA-Z][a-zA-Z0-9]*)[^>]*>", src))):
        out.append(f"raw HTML <{tag}> is printed as text; use Markdown instead")
    return out


def preview_pages(pdf: Path | None, docx: Path | None, out_dir: Path, max_pages: int = 6) -> list[Path]:
    """Render the first pages of the exported files to PNG so they can be looked at before
    sending. Uses pdftoppm (poppler); a .docx is first converted with LibreOffice when present."""
    out_dir.mkdir(parents=True, exist_ok=True)
    made = []
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        return made
    sources = []
    if pdf and pdf.exists():
        sources.append(("pdf", pdf))
    if docx and docx.exists():
        office = shutil.which("soffice") or shutil.which("libreoffice")
        if office:
            conv = Path(tempfile.mkdtemp(prefix="ezstudy-preview-"))
            try:
                subprocess.run([office, "--headless", "--convert-to", "pdf", "--outdir", str(conv), str(docx)],
                               capture_output=True, timeout=120)
            except (OSError, subprocess.TimeoutExpired):
                pass
            converted = conv / (docx.stem + ".pdf")
            if converted.exists():
                sources.append(("docx", converted))
    for label, src in sources:
        prefix = out_dir / f"{label}-page"
        try:
            subprocess.run([pdftoppm, "-r", "70", "-png", "-f", "1", "-l", str(max_pages), str(src), str(prefix)],
                           capture_output=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            continue
        made += sorted(out_dir.glob(f"{label}-page*.png"))
    return made


def png_size(path: Path) -> tuple[int, int] | None:
    try:
        with open(path, "rb") as f:
            head = f.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if head[:2] == b"\xff\xd8":                       # JPEG: walk the segments
            data = path.read_bytes()
            k = 2
            while k < len(data):
                if data[k] != 0xFF:
                    k += 1
                    continue
                marker, seg = data[k + 1], struct.unpack(">H", data[k + 2:k + 4])[0]
                if 0xC0 <= marker <= 0xC3:
                    h, w = struct.unpack(">HH", data[k + 5:k + 9])
                    return w, h
                k += 2 + seg
    except (OSError, struct.error):
        return None
    return None


# ===================================================================== HTML (Chrome)

PRINT_CSS = """
@page { size: A4; margin: 20mm 20mm 22mm;
  @bottom-left { content: "%(course)s"; font: 8pt %(font)s; color: #a39e98; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 8pt %(font)s; color: #a39e98; } }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font: 10.5pt/1.55 %(font)s; color: #1f1e1c; margin: 0; }
h1 { font-size: 20pt; line-height: 1.25; margin: 0 0 14pt; padding-bottom: 7pt; border-bottom: 2pt solid #0b6bcb; letter-spacing: -.2px; }
h2 { font-size: 14pt; margin: 18pt 0 6pt; padding-left: 8pt; border-left: 4pt solid #0b6bcb; line-height: 1.3; break-after: avoid; }
h1, h2, h3, h4, h5, h6 { break-inside: avoid; page-break-inside: avoid; page-break-after: avoid; }
p.label { break-after: avoid; page-break-after: avoid; margin-bottom: 3pt; }
h3 { font-size: 11.5pt; margin: 14pt 0 4pt; break-after: avoid; }
h4, h5, h6 { font-size: 10.5pt; margin: 10pt 0 2pt; color: #615d59; break-after: avoid; }
p, li, td, th, blockquote { overflow-wrap: break-word; }
p { margin: 0 0 7pt; } ul, ol { margin: 0 0 7pt; padding-left: 16pt; } li { margin: 1.5pt 0; }
a { color: #0b6bcb; text-decoration: none; }
code { font: 9pt %(mono)s; background: #f6f5f4; padding: 0 2.5pt; border-radius: 3pt; font-variant-ligatures: none; }
pre { font: 8.8pt/1.5 %(mono)s; background: #f6f5f4; padding: 7pt 9pt; border-radius: 5pt; white-space: pre-wrap;
  break-inside: avoid; margin: 0 0 8pt; font-variant-ligatures: none; }
pre code { background: none; padding: 0; }
blockquote { margin: 0 0 8pt; padding: 2pt 0 2pt 10pt; border-left: 2pt solid #e5e2de; color: #615d59; }
blockquote p { margin: 0 0 3pt; }
table { border-collapse: collapse; width: 100%%; margin: 2pt 0 10pt; font-size: 9.5pt; }
th, td { border-bottom: .6pt solid #e5e2de; padding: 4pt 6pt; text-align: left; vertical-align: top; }
th { background: #f6f5f4; color: #615d59; font-weight: 600; word-break: keep-all; }
tr { break-inside: avoid; }
hr { border: none; border-top: .6pt solid #e5e2de; margin: 12pt 0; }
img { max-width: 100%%; display: block; margin: 4pt auto 10pt; break-inside: avoid; }
.supp { color: #8a5a00; background: #fff6dc; padding: 0 2pt; border-radius: 2pt; }
"""
FONT = "Inter, -apple-system, \"Segoe UI\", \"PingFang SC\", \"Hiragino Sans GB\", \"Microsoft YaHei\", \"Noto Sans CJK SC\", \"WenQuanYi Zen Hei\", sans-serif"
MONO = "\"JetBrains Mono\", Menlo, Consolas, \"Noto Sans Mono CJK SC\", monospace"


def _supp_html(escaped: str) -> str:
    return SUPP_RE.sub(r'<span class="supp">\1</span>', escaped)


def runs_html(runs: list[Run]) -> str:
    out = []
    for text, st, href in runs:
        s = _supp_html(html.escape(text))
        if "code" in st:
            s = f"<code>{s}</code>"
        if "b" in st:
            s = f"<strong>{s}</strong>"
        if "i" in st:
            s = f"<em>{s}</em>"
        if href and re.match(r"^(https?:|mailto:|#)", href):
            s = f'<a href="{html.escape(href, quote=True)}">{s}</a>'
        out.append(s)
    return "".join(out)


def block_html(b: tuple) -> str:
    kind = b[0]
    if kind == "h":
        return f"<h{b[1]}>{runs_html(b[2])}</h{b[1]}>"
    if kind == "p":
        return f'<p class="label">{runs_html(b[1])}</p>' if is_label(b[1]) else f"<p>{runs_html(b[1])}</p>"
    if kind in ("ul", "ol"):
        cur, html_items = None, []
        for level, ordered, runs in b[1]:
            if level == 1 and cur is not None:
                html_items[-1][1].append(runs_html(runs))
            else:
                html_items.append([runs_html(runs), []])
                cur = len(html_items) - 1
        parts = []
        for item, subs in html_items:
            sub = "".join(f"<li>{x}</li>" for x in subs)
            parts.append(f"<li>{item}" + (f"<ul>{sub}</ul>" if sub else "") + "</li>")
        return f"<{kind}>{''.join(parts)}</{kind}>"
    if kind == "fields":
        return fields_html(b[1])
    if kind == "code":
        return f"<pre><code>{html.escape(b[2])}</code></pre>"
    if kind == "quote":
        return "<blockquote>" + "".join(f"<p>{runs_html(p)}</p>" for p in b[1]) + "</blockquote>"
    if kind == "table":
        head = "".join(f"<th>{runs_html(c)}</th>" for c in b[1])
        rows = "".join("<tr>" + "".join(f"<td>{runs_html(c)}</td>" for c in r) + "</tr>" for r in b[2])
        return f"<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>"
    if kind == "hr":
        return "<hr>"
    if kind == "img":
        path = Path(b[1])
        if path.exists():
            mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
            data = base64.b64encode(path.read_bytes()).decode()
            return f'<img src="data:{mime};base64,{data}" alt="{html.escape(b[2], quote=True)}">'
        return f"<p><em>[image not found: {html.escape(str(path.name))}]</em></p>"
    return ""


def fields_html(rows: list[tuple]) -> str:
    out = []
    for key, label, value, subs in rows:
        if key == "kw":
            val = "".join(f'<span class="kw">{_supp_html(html.escape(k))}</span>' for k in keywords(value))
        else:
            val = runs_html(value)
        if key == "test":
            lang = "zh" if is_cjk(label) else "en"
            val += '<span class="conf">' + "".join(f"<span>{c}</span>" for c in CONFIDENCE[lang]) + "</span>"
        if subs:
            val += "<ul>" + "".join(f'<li class="tr">{runs_html(r)}</li>' if zh_line(r) else f"<li>{runs_html(r)}</li>"
                                    for r in subs) + "</ul>"
        out.append(f'<div class="f f-{key}"><span class="lab">{html.escape(label)}</span><span class="val">{val}</span></div>')
    return f'<div class="fields">{"".join(out)}</div>'


FIELDS_CSS = """
.fields { margin: 0 0 2.5mm; }
.f { display: grid; grid-template-columns: 19mm 1fr; column-gap: 2mm; align-items: baseline; margin: 1.2mm 0; }
.f .lab { font-size: .85em; font-weight: 700; color: #8a8178; letter-spacing: 0; }
.f .val ul { margin: .5mm 0 0; }
.kw { display: inline-block; font-size: .92em; background: #eaf1fb; color: #2f5f9e; border-radius: 2.5mm;
  padding: 0 2.2mm; margin: 0 1.2mm .8mm 0; line-height: 1.6; }
.f-cue .val { justify-self: start; background: #fbf3e2; border-radius: 2mm; padding: .2mm 2mm; }
.f-test .val { color: #2f5f9e; }
.f .val li.tr { list-style: none; color: #7a6f64; font-size: .93em; margin-top: -.6mm; }
.f-pts .val > ul { margin-top: 0; }
.conf { display: inline-flex; gap: 3mm; margin-left: 3mm; font-size: .8em; color: #8a8178; white-space: nowrap; }
.conf span::before { content: ""; display: inline-block; width: 2.6mm; height: 2.6mm; border: .5pt solid #b9ad9e;
  border-radius: .6mm; margin-right: 1mm; vertical-align: -.2mm; }
"""


# ---- "notebook" style: a paper page, a centred title per section, numbered cards in point form

# Card titles that start an example / self-test / answer box instead of a numbered card.
BOX_KINDS = [
    ("example", re.compile(r"^(例题|例子|示例|举例|实例|Example|Worked example|E\.g\.)", re.I)),
    ("test", re.compile(r"^(自测|练习|小测|模拟|Self-test|Practice|Quiz|Mock)", re.I)),
    ("answer", re.compile(r"^(答案|参考答案|解答|Answers?|Solutions?)", re.I)),
    ("tip", re.compile(r"^(易错|注意|提示|小结|总结|记住|Pitfall|Tip|Note|Summary|Remember)", re.I)),
]
PAGE_RE = re.compile(r"(?:p\.\s?\d+(?:\s*[–,、-]\s*\d+)*(?:\s*[,、]\s*p\.\s?\d+)*|补充(?:内容)?\s*·\s*[待请]核实|Supplement\s*·\s*verify)")


def card_head(b: tuple) -> tuple[list[Run], str] | None:
    """A block that opens a card: a ### heading, or a short paragraph that starts in bold
    ("**周转时间** · p.2", "**自测**（答案在下方）"). Returns (title runs, page citation)."""
    if b[0] == "h" and b[1] >= 3:
        runs = b[2]
    elif b[0] == "p" and b[1] and "b" in b[1][0][1] and len(plain(b[1])) <= 60:
        runs = b[1]
        after = plain(runs[1:])
        rest = re.sub(r"[（(][^）)]*[）)]", "", PAGE_RE.sub("", after)).strip(" ·・-–|")
        # "**Term**：definition" or "**Bold start**, then a sentence" is content, not a card title
        if len(rest) > 24 or (re.match(r"\s*[：:，,。；;、]", after) and rest.strip("：:，,。；;、 ")):
            return None
    else:
        return None
    text = plain(runs)
    m = PAGE_RE.search(text)
    page = m.group(0) if m else ""
    title = [(t, st, h) for t, st, h in runs]
    if page:
        # drop the citation (and the separator before it) from the title text
        cleaned = []
        for t, st, h in title:
            t = t.replace(page, "")
            cleaned.append((t, st, h))
        title = cleaned
        while title and not plain(title[-1:]).strip(" ·・-–|"):
            title.pop()
        if title:
            t, st, h = title[-1]
            title[-1] = (t.rstrip(" ·・-–|"), st, h)
        title = [(re.sub(r"^\s*[·・|]\s*", " ", t) if k else t, st, h) for k, (t, st, h) in enumerate(title)]
    return title, page


def box_kind(title_runs: list[Run]) -> str:
    text = plain(title_runs).strip()
    for kind, rx in BOX_KINDS:
        if rx.match(text):
            return kind
    return "card"


def notebook_layout(blocks: list[tuple]) -> list[tuple]:
    """Group blocks for the notebook look, shared by the HTML, reportlab and Word writers:
    ("cover", runs) for the # title, ("sec", runs, first) for each ## section,
    ("box", kind, number, title runs, page, [blocks]) for a card and
    ("block", b) for anything outside a card."""
    items: list[tuple] = []
    deferred: list[tuple] = []   # a card's answer box waits for the end of its section (test first, then look)
    box = None
    first, card_no = True, 0
    for b in blocks:
        if b[0] == "h" and b[1] <= 2:
            items += deferred
            deferred = []
        if b[0] == "h" and b[1] == 1:
            box = None
            items.append(("cover", b[2]))
            continue
        if b[0] == "h" and b[1] == 2:
            box, card_no = None, 0
            items.append(("sec", b[2], first))
            first = False
            continue
        head = card_head(b)
        if head:
            title, page = head
            kind = box_kind(title)
            number = None
            if kind == "card" and b[0] == "p" and box and box[1] == "answer":
                # A bold sub-label inside an answer ("**Model answer**"), not a new card.
                box[5].append(b)
                continue
            if kind == "card":
                card_no += 1
                number = card_no
            if kind == "answer" and box and box[1] != "test" and card_no:
                # The answer to a card's self-test line (it may follow the card's example or pitfall box).
                box = ("box", kind, card_no, title, page, [])
                deferred.append(box)
                continue
            box = ("box", kind, number, title, page, [])
            items.append(box)
            continue
        if box:
            box[5].append(b)
        else:
            items.append(("block", b))
    return items + deferred


def notebook_body(blocks: list[tuple], course: str) -> str:
    out = []
    kicker = f'<div class="kicker">{html.escape(course)}</div>'
    for item in notebook_layout(blocks):
        if item[0] == "cover":
            out.append(f'<header class="cover">{kicker}<h1>{runs_html(item[1])}</h1><div class="bar"></div></header>')
        elif item[0] == "sec":
            cls = "sec first" if item[2] else "sec"
            out.append(f'<div class="{cls}">{kicker}<h2>{runs_html(item[1])}</h2><div class="bar"></div></div>')
        elif item[0] == "box":
            _, kind, number, title, page, body = item
            chip = f'<span class="chip">{_supp_html(html.escape(page))}</span>' if page else ""
            badge = f'<span class="dot">{number}</span>' if number else ""
            out.append(f'<section class="box {kind}"><div class="box-h">{badge}<span class="t">{runs_html(title)}</span>'
                       f'{chip}</div><div class="box-b">{"".join(block_html(b) for b in body)}</div></section>')
        else:
            out.append(block_html(item[1]))
    return "".join(out)


NOTEBOOK_BG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 297" width="210mm" height="297mm">'
    '<defs><pattern id="d" width="6" height="6" patternUnits="userSpaceOnUse">'
    '<circle cx="1" cy="1" r=".35" fill="#ddd2c2"/></pattern></defs>'
    '<rect width="210" height="297" fill="#fbf6ee"/><rect width="210" height="297" fill="url(#d)"/>'
    '<circle cx="200" cy="8" r="32" fill="#f9dcc2" opacity=".75"/>'
    '<circle cx="6" cy="292" r="28" fill="#d4e4f7" opacity=".85"/>'
    '<rect x="160" y="272" width="64" height="36" rx="11" fill="#e6efd6" opacity=".75" transform="rotate(-12 190 290)"/>'
    '</svg>')

# Handwriting-style fonts: LXGW WenKai (free, OFL) when installed, otherwise the Kai (楷体)
# fonts that ship with Windows and macOS. Nothing is downloaded.
HAND_FONT = ('"LXGW WenKai", "霞鹜文楷", "LXGW WenKai Screen", "KaiTi", "楷体", "STKaiti", "Kaiti SC", '
             '"Kaiti TC", "AR PL UKai CN", "AR PL UKai", "Noto Serif CJK SC", serif')

def _font_dirs() -> list[Path]:
    home = Path.home()
    dirs = [home / ".fonts", home / ".local/share/fonts", Path("/usr/share/fonts"), Path("/usr/local/share/fonts"),
            home / "Library/Fonts", Path("/Library/Fonts"), Path("/System/Library/Fonts"),
            Path("C:/Windows/Fonts")]
    if os.environ.get("LOCALAPPDATA"):
        dirs.append(Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts")
    return [d for d in dirs if d.is_dir()]


def find_hand_font() -> tuple[str, Path | None, Path | None]:
    """The handwriting font installed on this computer, for the Word file and the reportlab
    fallback: (family name, regular file, bold file). LXGW WenKai first, then Kai (楷体)."""
    found: dict[str, Path] = {}
    for d in _font_dirs():
        try:
            for f in d.rglob("*"):
                n = f.name.lower()
                if n.startswith("lxgwwenkai-") and n.endswith((".ttf", ".otf")) and "mono" not in n:
                    w = "bold" if "bold" in n else "regular" if ("regular" in n or "medium" in n) else ""
                    if w and (w not in found or "regular" in n):
                        found[w] = f
                elif n in ("simkai.ttf", "ukai.ttc") and "kai" not in found:
                    found["kai"] = f
        except OSError:
            continue
    if "regular" in found:
        return "LXGW WenKai", found["regular"], found.get("bold")
    if "kai" in found:
        return "KaiTi", found["kai"], None
    return ("Kaiti SC" if sys.platform == "darwin" else "KaiTi"), None, None


NOTEBOOK_CSS = """
@page { size: A4; margin: 22mm 20mm 20mm; background: #fbf6ee url(%(bg)s) no-repeat 0 0 / 210mm 297mm;
  @bottom-left { content: "%(course)s"; font: 8.5pt %(font)s; color: #9a8f83; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 8.5pt %(font)s; color: #9a8f83; } }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
/* Reading comfort: 1.75 line height, letters slightly apart, Chinese justified (docs/DESIGN.md). */
body { font: 11.5pt/1.75 %(font)s; color: #2b2a28; margin: 0; letter-spacing: .01em; }
html:lang(zh) body { letter-spacing: .045em; }
h1, h2, h3, h4, .box-h, .kicker, code, pre, table { letter-spacing: 0; }
p:lang(zh), li:lang(zh) { text-align: justify; text-justify: inter-character; }
.box-h strong, h1 strong, h2 strong { background: none; }
strong { font-weight: 700; background: linear-gradient(transparent 62%%, #ffe1ad 62%%, #ffe1ad 92%%, transparent 92%%); padding: 0 1px; }
.kicker { text-align: center; font-size: 9.5pt; letter-spacing: .16em; color: #9a8f83; margin-bottom: 3mm; }
.cover, .sec { text-align: center; break-inside: avoid; break-after: avoid; page-break-after: avoid; }
.sec { break-before: page; page-break-before: always; }
.sec.first { break-before: auto; page-break-before: auto; margin-top: 8mm; }
.cover .kicker + h1 { margin-top: 0; }
h1 { font-size: 27pt; line-height: 1.25; margin: 0 0 3mm; font-weight: 700; }
h2 { font-size: 22pt; line-height: 1.3; margin: 0 0 3mm; font-weight: 700; }
.sec.first .kicker { display: none; }
.bar { width: 44mm; height: 2.6mm; border-radius: 2mm; background: #f6c89f; margin: 0 auto 8mm; }
h3, h4 { font-size: 13pt; margin: 6mm 0 2mm; break-after: avoid; }
p { margin: 0 0 2.5mm; } p.label { break-after: avoid; }
ul, ol { margin: 0 0 2.5mm; padding-left: 6mm; } li { margin: .6mm 0; } li::marker { color: #3b7dd8; }
p, li, td, th { overflow-wrap: break-word; }
.box { background: rgba(255, 255, 255, .84); border-radius: 4.5mm; padding: 4.5mm 6mm 3mm; margin: 0 0 4.5mm;
  box-shadow: 0 .8mm 2.6mm rgba(120, 100, 70, .10); break-inside: avoid; page-break-inside: avoid; }
.box-h { display: flex; align-items: center; gap: 3mm; font-size: 13.5pt; font-weight: 700; margin-bottom: 1.8mm; }
.box-h .t { flex: 1; }
.dot { width: 7mm; height: 7mm; flex: none; border-radius: 50%%; background: #3b7dd8; color: #fff; font-size: 10pt;
  display: flex; align-items: center; justify-content: center; }
.chip { font-size: 9pt; font-weight: 400; color: #8a8178; background: #f3ede4; padding: .6mm 2.6mm; border-radius: 3mm; }
.box.example { background: #fff8ec; border: 1.1pt dashed #3b7dd8; box-shadow: none; }
.box.example .box-h .t, .box.test .box-h .t { color: #3b7dd8; }
.box.test { background: #f1f6fd; box-shadow: none; }
.box.answer { background: #f2f7ec; box-shadow: none; }
.box.answer .box-h .t { color: #4f7a2c; }
.box.tip { background: #fdf1e7; box-shadow: none; }
.box.tip .box-h .t { color: #b54708; }
code { font: 9.5pt %(mono)s; background: #f3ede4; padding: 0 2pt; border-radius: 2pt; font-variant-ligatures: none; }
pre { font: 9pt/1.5 %(mono)s; background: rgba(243, 237, 228, .9); padding: 3mm 4mm; border-radius: 3mm; white-space: pre-wrap;
  break-inside: avoid; margin: 1mm 0 3mm; font-variant-ligatures: none; }
pre code { background: none; padding: 0; }
blockquote { margin: 0 0 4mm; padding: 2.5mm 4mm; background: rgba(255, 255, 255, .7); border-left: 1.6mm solid #f6c89f;
  border-radius: 2mm; color: #5d5650; }
blockquote p { margin: 0; }
table { border-collapse: collapse; width: 100%%; margin: 1mm 0 3mm; font-size: 10.5pt; background: rgba(255, 255, 255, .6); }
th, td { border-bottom: .6pt solid #e7ddcf; padding: 1.6mm 3mm; text-align: left; vertical-align: top; }
th { color: #8a8178; font-weight: 700; word-break: keep-all; }
tr { break-inside: avoid; }
hr { border: none; border-top: .8pt dashed #d8cbb8; margin: 5mm 0; }
img { max-width: 100%%; max-height: 150mm; display: block; margin: 2mm auto 4mm; break-inside: avoid; border-radius: 2mm; }
a { color: #3b7dd8; text-decoration: none; }
.supp { color: #8a5a00; background: #fff1c9; padding: 0 1.5pt; border-radius: 2pt; }
"""

STYLES_AVAILABLE = ("notebook", "plain")


def _texts(x) -> list[str]:
    if isinstance(x, str):
        return [x]
    if isinstance(x, (list, tuple)):
        return [t for item in x for t in _texts(item)]
    return []


def page_lang(title: str, blocks: list[tuple]) -> str:
    """zh when Chinese takes up more of the page than Latin text, else en (sets letter spacing and
    justification). Bilingual notes with English model answers and short Chinese glosses count as en,
    so English sentences are not spread out by the Chinese letter spacing."""
    text = title + "".join(_texts(blocks))
    cjk = sum("\u4e00" <= ch <= "\u9fff" for ch in text)
    latin = sum(ch.isascii() and ch.isalpha() for ch in text)
    return "zh" if cjk * 2 >= latin else "en"


def to_html(blocks: list[tuple], title: str, course: str, style: str = "notebook", font_file: Path | None = None) -> str:
    esc_course = course.replace("\\", "\\\\").replace('"', '\\"')
    if style == "plain":
        body = "".join(block_html(b) for b in blocks)
        css = PRINT_CSS % {"course": esc_course, "font": FONT, "mono": MONO} + FIELDS_CSS
    else:
        body = notebook_body(blocks, course)
        bg = "data:image/svg+xml;base64," + base64.b64encode(NOTEBOOK_BG.encode()).decode()
        font = HAND_FONT
        face = ""
        if font_file and font_file.exists():
            # A font file the user chose, embedded from disk (never fetched).
            fmt = {".ttf": "truetype", ".otf": "opentype", ".woff2": "woff2", ".woff": "woff"}.get(font_file.suffix.lower(), "truetype")
            data = base64.b64encode(font_file.read_bytes()).decode()
            face = (f"@font-face {{ font-family: 'EzStudy Hand'; src: url(data:font/{fmt};base64,{data}) "
                    f"format('{fmt}'); }}\n")
            font = "'EzStudy Hand', " + HAND_FONT
        css = face + NOTEBOOK_CSS % {"course": esc_course, "font": font, "mono": MONO, "bg": bg} + FIELDS_CSS
    lang = page_lang(title, blocks)
    return (f"<!DOCTYPE html><html lang='{lang}'><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
            f"<style>{css}</style></head><body>{body}</body></html>")


def find_chrome() -> str | None:
    env = os.environ.get("EZSTUDY_CHROME")
    if env:
        return env
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if Path(p).exists():
            return p
    return None


def pdf_chrome(html_text: str, out: Path, workdir: Path) -> bool:
    chrome = find_chrome()
    if not chrome:
        return False
    page = workdir / "print.html"
    page.write_text(html_text, encoding="utf-8")
    cmd = [chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
           "--disable-extensions", "--no-first-run",
           # The notes stay local: no update checks, sync, metrics or other background requests.
           "--disable-background-networking", "--disable-component-update", "--disable-sync",
           "--disable-default-apps", "--metrics-recording-only", "--no-default-browser-check", f"--user-data-dir={workdir / 'chrome-profile'}",
           f"--print-to-pdf={out}", page.as_uri()]
    try:
        subprocess.run(cmd, capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return out.exists() and out.stat().st_size > 0


# ===================================================================== PDF (reportlab)

# Characters that common CJK fallback fonts lack, mapped to close equivalents (reportlab has no font fallback).
RL_GLYPHS = str.maketrans({"\u2212": "-", "\u2248": "≈", "\u2192": "→"})

CJK_FONTS = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Light.ttc",
    "C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/simhei.ttf",
]


def pdf_reportlab(blocks: list[tuple], title: str, course: str, out: Path, style: str = "notebook",
                  font_file: Path | None = None) -> bool:
    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_LEFT
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.platypus import (HRFlowable, Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                        Spacer, Table, TableStyle, XPreformatted)
    except ImportError:
        return False

    notebook = style == "notebook"
    font = None
    if notebook:
        # Handwriting font: the --font file (.ttf/.otf), else LXGW WenKai / Kai found on this computer.
        _, reg, bold = find_hand_font()
        if font_file and font_file.suffix.lower() in (".ttf", ".otf"):
            reg, bold = font_file, None
        if reg:
            try:
                pdfmetrics.registerFont(TTFont("EzHand", str(reg), subfontIndex=0) if str(reg).endswith(".ttc")
                                        else TTFont("EzHand", str(reg)))
                font = "EzHand"
                if bold:
                    pdfmetrics.registerFont(TTFont("EzHand-Bold", str(bold)))
            except Exception:  # noqa: BLE001 - fall back to the plain CJK font
                font = None
    for path in ([] if font else CJK_FONTS):
        if Path(path).exists():
            try:
                pdfmetrics.registerFont(TTFont("EzSans", path, subfontIndex=0) if path.endswith(".ttc")
                                        else TTFont("EzSans", path))
                font = "EzSans"
                break
            except Exception:  # noqa: BLE001 - try the next font
                continue
    if font is None:
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
        font = "STSong-Light"
    from reportlab.lib.fonts import addMapping
    bold_font = "EzHand-Bold" if font == "EzHand" and "EzHand-Bold" in pdfmetrics.getRegisteredFontNames() else font
    for b, i in ((0, 0), (1, 0), (0, 1), (1, 1)):
        addMapping(font, b, i, bold_font if b else font)
    mono = "Courier"

    hexc = lambda k: colors.HexColor("#" + C[k])  # noqa: E731
    base = ParagraphStyle("base", fontName=font, fontSize=11 if notebook else 10.5, leading=19 if notebook else 16,
                          textColor=colors.HexColor("#" + NB["text"]) if notebook else hexc("text"),
                          spaceAfter=6, alignment=TA_LEFT, wordWrap="CJK")
    st = {
        "h1": ParagraphStyle("h1", parent=base, keepWithNext=1, fontSize=20, leading=26, spaceAfter=4),
        "h2": ParagraphStyle("h2", parent=base, keepWithNext=1, fontSize=14, leading=18, spaceBefore=10, spaceAfter=4),
        "h3": ParagraphStyle("h3", parent=base, keepWithNext=1, fontSize=11.5, leading=16, spaceBefore=8, spaceAfter=3),
        "h4": ParagraphStyle("h4", parent=base, keepWithNext=1, fontSize=10.5, leading=15, spaceBefore=6, textColor=hexc("muted")),
        "label": ParagraphStyle("label", parent=base, keepWithNext=1, spaceAfter=3),
        "quote": ParagraphStyle("quote", parent=base, textColor=hexc("muted"), leftIndent=10),
        "cell": ParagraphStyle("cell", parent=base, fontSize=9.5, leading=13, spaceAfter=0),
        "code": ParagraphStyle("code", parent=base, fontName=mono, fontSize=8.5, leading=12, spaceAfter=0),
    }

    def rl(runs: list[Run]) -> str:
        out = []
        for text, sty, href in runs:
            s = html.escape(text.translate(RL_GLYPHS), quote=False)
            s = SUPP_RE.sub(lambda m: f'<font color="#{C["warn"]}">{m.group(1)}</font>', s)
            if "code" in sty:
                s = f'<font face="{mono}" backColor="#{C["surface"]}">{s}</font>' if s.isascii() else s
            if "b" in sty:
                s = f"<b>{s}</b>"
            if "i" in sty:
                s = f"<i>{s}</i>"
            if href and re.match(r"^https?:", href):
                s = f'<a href="{html.escape(href, quote=True)}" color="#{C["accent"]}">{s}</a>'
            out.append(s)
        return "".join(out)

    full_width = A4[0] - 40 * mm

    def flow(b: tuple, width: float = full_width) -> list:
        story: list = []
        kind = b[0]
        if kind == "h":
            level = min(b[1], 4)
            p = Paragraph(rl(b[2]), st[f"h{level}"])
            if level == 1:
                story += [p, HRFlowable(width="100%", thickness=2, color=hexc("accent"), spaceBefore=2, spaceAfter=10)]
            elif level == 2:
                t = Table([["", p]], colWidths=[4, width - 4])
                t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), hexc("accent")), ("LEFTPADDING", (1, 0), (1, 0), 8),
                                       ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0),
                                       ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                                       ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
                after = Spacer(1, 4)
                t.keepWithNext = after.keepWithNext = 1   # never leave a heading at the foot of a page
                story += [Spacer(1, 8), t, after]
            else:
                story.append(p)
        elif kind == "p":
            story.append(Paragraph(rl(b[1]), st["label"] if is_label(b[1]) else base))
        elif kind in ("ul", "ol"):
            # Numbered by hand so each level counts on its own (a nested list must not
            # continue the parent's numbering) and nested bullets get their own marker.
            counters: dict[int, int] = {}
            for level, ordered, runs in b[1]:
                for deeper in [k for k in counters if k > level]:
                    del counters[deeper]
                is_ol = ordered if level else kind == "ol"
                counters[level] = counters.get(level, 0) + 1
                mark = f"{counters[level]}." if is_ol else ("•" if level == 0 else "–")
                ps = ParagraphStyle(f"li{level}", parent=base, leftIndent=16 + 16 * level, bulletIndent=4 + 16 * level,
                                    bulletFontName="Helvetica", bulletFontSize=9, bulletColor=hexc("muted"),
                                    spaceAfter=3)
                story.append(Paragraph(rl(runs), ps, bulletText=mark))
            story.append(Spacer(1, 4))
        elif kind == "code":
            # Courier is 0.6 em wide: wrap long lines by hand (with the indent kept) so
            # nothing runs off the page.
            per_line = max(20, int((width - 16) / (0.6 * st["code"].fontSize)))
            wrapped = []
            for line in b[2].translate(RL_GLYPHS).split("\n"):
                indent = len(line) - len(line.lstrip(" "))
                while len(line) > per_line:
                    cut = line.rfind(" ", indent + 1, per_line)
                    cut = cut if cut > indent + 10 else per_line
                    wrapped.append(line[:cut])
                    line = " " * (indent + 4) + line[cut:].lstrip(" ")
                wrapped.append(line)
            pre = XPreformatted(html.escape("\n".join(wrapped), quote=False), st["code"])
            t = Table([[pre]], colWidths=[width])
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), hexc("surface")), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                                   ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
            story += [t, Spacer(1, 6)]
        elif kind == "quote":
            inner = [Paragraph(rl(p), st["quote"]) for p in b[1]]
            t = Table([[inner]], colWidths=[width])
            t.setStyle(TableStyle([("LINEBEFORE", (0, 0), (0, -1), 2, hexc("line")), ("LEFTPADDING", (0, 0), (-1, -1), 4)]))
            story.append(t)
        elif kind == "table":
            data = [[Paragraph(rl(c), st["cell"]) for c in b[1]]] + \
                   [[Paragraph(rl(c), st["cell"]) for c in r] for r in b[2]]
            t = Table(data, colWidths=[width * w for w in col_weights(b[1], b[2])], repeatRows=1)
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), hexc("surface")),
                                   ("TEXTCOLOR", (0, 0), (-1, 0), hexc("muted")),
                                   ("LINEBELOW", (0, 0), (-1, -1), 0.6, hexc("line")),
                                   ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            story += [t, Spacer(1, 8)]
        elif kind == "fields":
            lab_st = ParagraphStyle("flab", parent=base, fontName=bold_font, fontSize=base.fontSize - 1.5,
                                    textColor=colors.HexColor("#8A8178"), spaceAfter=0)
            val_st = ParagraphStyle("fval", parent=base, spaceAfter=0)
            rows, cmds = [], [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                              ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 1.2),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2)]
            for r, (key, label, value, subs) in enumerate(b[1]):
                if not plain(value).strip() and subs:   # "Key points:" with its sentences below
                    value, subs = [("– ", frozenset(), None)] + list(subs[0]), subs[1:]
                if key == "kw":
                    val = " ".join(f'<font backColor="#EAF1FB" color="#2F5F9E">&nbsp;{html.escape(k)}&nbsp;</font>'
                                   for k in keywords(value))
                else:
                    val = rl(value)
                if key == "test":
                    lang = "zh" if is_cjk(label) else "en"
                    val = f'<font color="#2F5F9E">{val}</font>&nbsp;&nbsp;<font size="8" color="#8A8178">' + \
                          "&nbsp;&nbsp;".join(f"[&nbsp;&nbsp;] {c}" for c in CONFIDENCE[lang]) + "</font>"
                if key == "cue":
                    cmds.append(("BACKGROUND", (1, r), (1, r), colors.HexColor("#FBF3E2")))
                for sub in subs:
                    val += ('<br/><font color="#7A6F64">&nbsp;&nbsp;&nbsp;' + rl(sub) + "</font>") if zh_line(sub) \
                        else "<br/>– " + rl(sub)
                rows.append([Paragraph(html.escape(label), lab_st), Paragraph(val, val_st)])
            t = Table(rows, colWidths=[19 * mm, width - 19 * mm])
            t.setStyle(TableStyle(cmds))
            story += [t, Spacer(1, 4)]
        elif kind == "hr":
            story.append(HRFlowable(width="100%", thickness=0.6, color=hexc("line"), spaceBefore=6, spaceAfter=6))
        elif kind == "img":
            size = png_size(Path(b[1])) if Path(b[1]).exists() else None
            if size:
                w, h = size
                scale = min(1.0, width / (w * 0.75)) * 0.75
                story += [Image(str(b[1]), width=w * scale, height=h * scale), Spacer(1, 6)]
        return story

    def notebook_story() -> list:
        from reportlab.lib.enums import TA_CENTER
        kick = ParagraphStyle("kick", parent=base, alignment=TA_CENTER, fontSize=9, leading=12,
                              textColor=nb("muted"), spaceAfter=3, keepWithNext=1)
        big = {1: ParagraphStyle("nb1", parent=base, alignment=TA_CENTER, fontName=bold_font, fontSize=26, leading=32,
                                 spaceAfter=2, keepWithNext=1),
               2: ParagraphStyle("nb2", parent=base, alignment=TA_CENTER, fontName=bold_font, fontSize=21, leading=27,
                                 spaceAfter=2, keepWithNext=1)}
        head_st = ParagraphStyle("boxh", parent=base, fontName=bold_font, fontSize=13, leading=18, spaceAfter=0)
        chip_st = ParagraphStyle("chip", parent=base, fontSize=8.5, leading=11, textColor=nb("chip_text"), spaceAfter=0,
                                 alignment=2)
        dot_st = ParagraphStyle("dot", parent=base, fontName=bold_font, fontSize=10, leading=13, alignment=TA_CENTER,
                                textColor=colors.white, spaceAfter=0)
        story: list = []

        def bar() -> Table:
            t = Table([[""]], colWidths=[44 * mm], rowHeights=[2.6 * mm])
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), nb("bar")), ("ROUNDEDCORNERS", [1.3 * mm] * 4)]))
            t.hAlign = "CENTER"
            t.keepWithNext = 1
            return t

        for item in notebook_layout(blocks):
            if item[0] in ("cover", "sec"):
                if item[0] == "sec" and not item[2]:
                    story.append(PageBreak())
                if not (item[0] == "sec" and item[2]):
                    story.append(Paragraph(html.escape(course), kick))
                else:
                    story.append(Spacer(1, 8 * mm))
                story += [Paragraph(rl(item[1]), big[1 if item[0] == "cover" else 2]), Spacer(1, 2 * mm), bar(),
                          Spacer(1, 7 * mm)]
                story[-1].keepWithNext = 1
            elif item[0] == "box":
                _, kind, number, title_runs, page, body = item
                fill, line, btype, tcolor = BOX_STYLE[kind]
                inner = full_width - 12 * mm
                hs = ParagraphStyle(f"bh-{kind}", parent=head_st, textColor=colors.HexColor("#" + tcolor))
                cells, widths = [], []
                if number:
                    d = Table([[Paragraph(str(number), dot_st)]], colWidths=[6.5 * mm], rowHeights=[6.5 * mm])
                    d.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), nb("accent")),
                                           ("ROUNDEDCORNERS", [3.25 * mm] * 4), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                           ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
                    cells.append(d)
                    widths.append(9 * mm)
                chip_w = 26 * mm if page else 0
                cells.append(Paragraph(rl(title_runs), hs))
                widths.append(inner - sum(widths) - chip_w)
                if page:
                    cells.append(Paragraph(f'<font backColor="#{NB["chip"]}">&nbsp;{html.escape(page)}&nbsp;</font>', chip_st))
                    widths.append(chip_w)
                h = Table([cells], colWidths=widths)
                h.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                       ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                                       ("BOTTOMPADDING", (0, 0), (-1, -1), 2 * mm)]))
                rows = [[h]] + [[f] for b in body for f in flow(b, inner)]
                t = Table(rows, colWidths=[full_width])
                cmds = [("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#" + fill)),
                        ("LEFTPADDING", (0, 0), (-1, -1), 6 * mm), ("RIGHTPADDING", (0, 0), (-1, -1), 6 * mm),
                        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                        ("TOPPADDING", (0, 0), (-1, 0), 4.5 * mm), ("BOTTOMPADDING", (0, -1), (-1, -1), 3 * mm),
                        ("ROUNDEDCORNERS", [4.5 * mm] * 4)]
                if btype == "dashed":
                    cmds.append(("BOX", (0, 0), (-1, -1), 1.1, colors.HexColor("#" + line), None, (3, 2)))
                t.setStyle(TableStyle(cmds))
                story += [KeepTogether([t]), Spacer(1, 4.5 * mm)]
            else:
                story += flow(item[1])
        return story

    nb = lambda k: colors.HexColor("#" + NB[k])  # noqa: E731

    def footer(canvas, doc):
        canvas.saveState()
        if notebook:
            # paper, dot grid and three soft corner shapes (same as the HTML background)
            pw, ph = A4
            canvas.setFillColor(nb("paper"))
            canvas.rect(0, 0, pw, ph, stroke=0, fill=1)
            canvas.setFillColor(nb("dots"))
            step = 6 * mm
            yy = ph - 1 * mm
            while yy > 0:
                xx = 1 * mm
                while xx < pw:
                    canvas.circle(xx, yy, 0.35 * mm, stroke=0, fill=1)
                    xx += step
                yy -= step
            canvas.setFillAlpha(0.8)
            canvas.setFillColor(nb("peach"))
            canvas.circle(pw - 10 * mm, ph - 8 * mm, 32 * mm, stroke=0, fill=1)
            canvas.setFillColor(nb("blue"))
            canvas.circle(6 * mm, 5 * mm, 28 * mm, stroke=0, fill=1)
            canvas.setFillAlpha(1)
        canvas.setFont(font, 8)
        canvas.setFillColor(nb("muted") if notebook else hexc("faint"))
        canvas.drawString(20 * mm, 12 * mm, course[:90])
        canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, str(doc.page))
        canvas.restoreState()

    if notebook:
        story = notebook_story()
    else:
        story = [f for b in blocks for f in flow(b)]
    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=22 * mm,
                            bottomMargin=22 * mm, title=title)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return out.exists()


# ===================================================================== DOCX

W_NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')
LATIN, EAST, CODE_FONT = "Calibri", "Microsoft YaHei", "Consolas"


def x(s: str) -> str:
    return html.escape(s, quote=True)


def _rpr(st: frozenset = frozenset(), color: str | None = None, shade: str | None = None, mark: bool = False) -> str:
    parts = []
    if "code" in st:
        parts.append(f'<w:rFonts w:ascii="{CODE_FONT}" w:hAnsi="{CODE_FONT}" w:eastAsia="{EAST}"/>')
    if "b" in st:
        parts.append("<w:b/>")
    if "i" in st:
        parts.append("<w:i/>")
    if color:
        parts.append(f'<w:color w:val="{color}"/>')
    if "code" in st:
        parts.append('<w:sz w:val="19"/>')
    if mark and "b" in st and "code" not in st:
        parts.append(f'<w:u w:val="thick" w:color="{NB["mark"]}"/>')   # a highlighter stroke under key words
    if shade or "code" in st:
        parts.append(f'<w:shd w:val="clear" w:color="auto" w:fill="{shade or C["surface"]}"/>')
    return f"<w:rPr>{''.join(parts)}</w:rPr>" if parts else ""


# Notebook palette (shared by the Word file and the reportlab fallback; the HTML has the same values).
NB = {"paper": "FBF6EE", "dots": "DDD2C2", "peach": "F9DCC2", "blue": "D4E4F7", "green": "E6EFD6",
      "bar": "F6C89F", "mark": "F6C89F", "accent": "3B7DD8", "muted": "9A8F83", "chip": "F3EDE4", "chip_text": "8A8178",
      "card": "FFFFFF", "card_line": "EFE5D6", "example": "FFF8EC", "test": "F1F6FD", "answer": "F2F7EC", "tip": "FDF1E7",
      "answer_text": "4F7A2C", "tip_text": "B54708", "text": "2B2A28"}
BOX_STYLE = {   # kind: (fill, border colour, border type, title colour)
    "card": (NB["card"], NB["card_line"], "single", NB["text"]),
    "example": (NB["example"], NB["accent"], "dashed", NB["accent"]),
    "test": (NB["test"], NB["test"], "single", NB["accent"]),
    "answer": (NB["answer"], NB["answer"], "single", NB["answer_text"]),
    "tip": (NB["tip"], NB["tip"], "single", NB["tip_text"]),
}


class Docx:
    def __init__(self, notebook: bool = False, hand_font: str | None = None, cjk: bool = True):
        self.notebook = notebook
        self.cjk = cjk
        self.hand_font = hand_font
        self.mark = notebook
        self.body: list[str] = []
        self.rels: list[tuple[str, str, str, bool]] = []   # id, type, target, external
        self.media: list[tuple[str, bytes]] = []
        self.nums: list[str] = []                         # "bullet" | "decimal" per w:num
        self.pic_id = 0

    def rel(self, kind: str, target: str, external: bool = False) -> str:
        rid = f"rId{len(self.rels) + 10}"
        self.rels.append((rid, kind, target, external))
        return rid

    def runs(self, runs: list[Run], base_color: str | None = None) -> str:
        out = []
        for text, st, href in runs:
            pieces = SUPP_RE.split(text)
            xml = ""
            for k, piece in enumerate(pieces):
                if not piece:
                    continue
                supp = k % 2 == 1
                color = C["warn"] if supp else (C["accent"] if href else base_color)
                xml += (f'<w:r>{_rpr(st, color, C["warn_bg"] if supp else None, self.mark)}'
                        f'<w:t xml:space="preserve">{x(piece)}</w:t></w:r>')
            if href and re.match(r"^(https?:|mailto:)", href):
                rid = self.rel("http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", href, True)
                xml = f'<w:hyperlink r:id="{rid}">{xml}</w:hyperlink>'
            out.append(xml)
        return "".join(out)

    def para(self, inner: str, style: str | None = None, extra_ppr: str = "") -> None:
        ppr = (f'<w:pStyle w:val="{style}"/>' if style else "") + extra_ppr
        self.body.append(f"<w:p>{f'<w:pPr>{ppr}</w:pPr>' if ppr else ''}{inner}</w:p>")

    def new_num(self, kind: str) -> int:
        self.nums.append(kind)
        return len(self.nums)

    def image(self, path: Path, alt: str) -> None:
        size = png_size(path)
        if not size:
            return
        self.pic_id += 1
        ext = path.suffix.lower().lstrip(".") or "png"
        name = f"image{self.pic_id}.{ 'jpeg' if ext == 'jpg' else ext}"
        self.media.append((name, path.read_bytes()))
        rid = self.rel("http://schemas.openxmlformats.org/officeDocument/2006/relationships/image", f"media/{name}")
        w_px, h_px = size
        w_cm = min(MAX_IMG_CM, w_px / 96 * 2.54 / 2 if w_px > 1200 else w_px / 96 * 2.54)
        cx = int(w_cm * 360000)
        cy = int(cx * h_px / w_px)
        n = self.pic_id
        self.para(
            f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:docPr id="{n}" name="Picture {n}" descr="{x(alt)}"/><wp:cNvGraphicFramePr/>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{n}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
            f'</wp:inline></w:drawing></w:r>', extra_ppr='<w:jc w:val="center"/>')

    def table(self, head: list, rows: list, width: int = 9000) -> None:
        widths = [max(500, int(width * w)) for w in col_weights(head, rows)]
        grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)

        def row(cells, header=False):
            tcs = []
            for c, cw in zip(cells, widths):
                shade = f'<w:shd w:val="clear" w:color="auto" w:fill="{C["surface"]}"/>' if header else ""
                inner = self.runs(c, C["muted"] if header else None)
                if header:
                    inner = inner.replace("<w:r><w:rPr>", "<w:r><w:rPr><w:b/>").replace("<w:r><w:t", "<w:r><w:rPr><w:b/></w:rPr><w:t")
                tcs.append(f'<w:tc><w:tcPr><w:tcW w:w="{cw}" w:type="dxa"/>{shade}</w:tcPr>'
                           f'<w:p><w:pPr><w:pStyle w:val="TableText"/></w:pPr>{inner}</w:p></w:tc>')
            trpr = "<w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>" if header else "<w:trPr><w:cantSplit/></w:trPr>"
            return f"<w:tr>{trpr}{''.join(tcs)}</w:tr>"

        self.body.append(
            f'<w:tbl><w:tblPr><w:tblStyle w:val="EzTable"/><w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:tblLayout w:type="fixed"/></w:tblPr>'
            f'<w:tblGrid>{grid}</w:tblGrid>{row(head, True)}{"".join(row(r) for r in rows)}</w:tbl>')
        self.para("", "Spacer")

    def build(self, blocks: list[tuple], table_width: int = 9000) -> None:
        for b in blocks:
            kind = b[0]
            if kind == "h":
                level = min(b[1], 4)
                self.para(self.runs(b[2]), "Title" if level == 1 else f"Heading{level - 1}")
            elif kind == "p":
                self.para(self.runs(b[1]), None, "<w:keepNext/>" if is_label(b[1]) else "")
            elif kind in ("ul", "ol"):
                num_top = self.new_num("decimal" if kind == "ol" else "bullet")
                for level, ordered, runs in b[1]:
                    self.para(self.runs(runs), "ListParagraph",
                              f'<w:numPr><w:ilvl w:val="{level}"/><w:numId w:val="{num_top}"/></w:numPr>')
            elif kind == "code":
                for line in b[2].split("\n") or [""]:
                    self.para(f'<w:r><w:t xml:space="preserve">{x(line)}</w:t></w:r>', "Code")
                self.para("", "Spacer")
            elif kind == "quote":
                for p in b[1]:
                    self.para(self.runs(p, C["muted"]), "Quote")
            elif kind == "table":
                self.table(b[1], b[2], table_width)
            elif kind == "fields":
                for key, label, value, subs in b[1]:
                    if not plain(value).strip() and subs:   # "Key points:" with its sentences below
                        value, subs = [("– ", frozenset(), None)] + list(subs[0]), subs[1:]
                    lab = (f'<w:r><w:rPr><w:b/><w:color w:val="8A8178"/><w:sz w:val="19"/></w:rPr>'
                           f'<w:t xml:space="preserve">{x(label)}</w:t></w:r><w:r><w:tab/></w:r>')
                    if key == "kw":
                        val = '<w:r><w:t xml:space="preserve"> </w:t></w:r>'.join(
                            f'<w:r>{_rpr(frozenset(), "2F5F9E", "EAF1FB")}<w:t xml:space="preserve"> {x(k)} </w:t></w:r>'
                            for k in keywords(value))
                    elif key == "cue":
                        val = "".join(f'<w:r>{_rpr(st, None, "FBF3E2")}<w:t xml:space="preserve">{x(t)}</w:t></w:r>'
                                      for t, st, _ in value)
                    else:
                        val = self.runs(value, "2F5F9E" if key == "test" else None)
                    if key == "test":
                        lang = "zh" if is_cjk(label) else "en"
                        val += (f'<w:r><w:rPr><w:color w:val="8A8178"/><w:sz w:val="17"/></w:rPr><w:t xml:space="preserve">'
                                f'   {"   ".join("☐ " + c for c in CONFIDENCE[lang])}</w:t></w:r>')
                    self.para(lab + val, None, '<w:tabs><w:tab w:val="left" w:pos="1080"/></w:tabs>'
                              '<w:ind w:left="1080" w:hanging="1080"/><w:spacing w:before="20" w:after="60"/>')
                    for sub in subs:
                        if zh_line(sub):
                            self.para(self.runs(sub, "7A6F64"), None,
                                      '<w:ind w:left="1480"/><w:spacing w:before="0" w:after="60"/>')
                        else:
                            self.para('<w:r><w:t xml:space="preserve">– </w:t></w:r>' + self.runs(sub), None,
                                      '<w:ind w:left="1280"/><w:spacing w:before="0" w:after="0"/>')
            elif kind == "hr":
                self.para("", None, f'<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="1" w:color="{C["line"]}"/></w:pBdr>')
            elif kind == "img":
                if Path(b[1]).exists():
                    self.image(Path(b[1]), b[2])

    # ---- notebook look: paper page, centred titles, one card per point
    TEXT_W = 9412   # A4 width minus 2 x 1247 twips margins

    def _title_block(self, runs: list[Run], course: str, level: int, page_break: bool, kicker: bool = True) -> None:
        kick_ppr = '<w:jc w:val="center"/><w:spacing w:before="0" w:after="60"/><w:keepNext/>'
        if page_break:
            kick_ppr = "<w:pageBreakBefore/>" + kick_ppr
        self.para("" if not kicker else f'<w:r><w:rPr><w:color w:val="{NB["muted"]}"/><w:spacing w:val="30"/><w:sz w:val="18"/></w:rPr>'
                  f'<w:t xml:space="preserve">{x(course)}</w:t></w:r>', None, kick_ppr)
        self.mark = False
        size = 54 if level == 1 else 44
        inner = self.runs(runs).replace("<w:r><w:rPr>", f'<w:r><w:rPr><w:b/><w:spacing w:val="0"/><w:sz w:val="{size}"/>').replace(
            "<w:r><w:t", f'<w:r><w:rPr><w:b/><w:spacing w:val="0"/><w:sz w:val="{size}"/></w:rPr><w:t')
        self.mark = True
        self.para(inner, "Title" if level == 1 else "Heading1",
                  '<w:keepNext/><w:jc w:val="center"/><w:spacing w:before="0" w:after="40" w:line="300" w:lineRule="auto"/>')
        side = (self.TEXT_W - 2500) // 2   # a short centred bar under the title
        self.para("", None, f'<w:pBdr><w:bottom w:val="single" w:sz="24" w:space="1" w:color="{NB["bar"]}"/></w:pBdr>'
                            f'<w:spacing w:before="0" w:after="360" w:line="160" w:lineRule="exact"/>'
                            f'<w:ind w:left="{side}" w:right="{side}"/>')

    def _card(self, kind: str, number: int | None, title: list[Run], page: str, body: list[tuple]) -> None:
        fill, line, btype, tcolor = BOX_STYLE[kind]
        pad = 260
        inner_w = self.TEXT_W - 2 * pad
        head = ""
        if number:
            head += (f'<w:r><w:rPr><w:b/><w:color w:val="FFFFFF"/><w:sz w:val="20"/>'
                     f'<w:shd w:val="clear" w:color="auto" w:fill="{NB["accent"]}"/></w:rPr>'
                     f'<w:t xml:space="preserve"> {number} </w:t></w:r><w:r><w:t xml:space="preserve">  </w:t></w:r>')
        self.mark = False
        head += self.runs(title, tcolor).replace("<w:r><w:rPr>", '<w:r><w:rPr><w:b/><w:sz w:val="26"/>').replace(
            "<w:r><w:t", '<w:r><w:rPr><w:b/><w:sz w:val="26"/></w:rPr><w:t')
        self.mark = True
        if page:
            head += (f'<w:r><w:tab/></w:r><w:r><w:rPr><w:color w:val="{NB["chip_text"]}"/><w:sz w:val="17"/>'
                     f'<w:shd w:val="clear" w:color="auto" w:fill="{NB["chip"]}"/></w:rPr>'
                     f'<w:t xml:space="preserve"> {x(page)} </w:t></w:r>')
        outer, self.body = self.body, []
        self.para(head, None, f'<w:keepNext/><w:tabs><w:tab w:val="right" w:pos="{inner_w}"/></w:tabs>'
                              '<w:spacing w:before="0" w:after="100"/>')
        self.build(body, inner_w - 100)
        if not self.body[-1].startswith("<w:p>") and not self.body[-1].startswith("<w:p "):
            self.para("", "Spacer")   # a table cell must end with a paragraph
        cell, self.body = "".join(self.body), outer
        borders = "".join(f'<w:{side} w:val="{btype}" w:sz="{8 if btype == "dashed" else 6}" w:space="0" w:color="{line}"/>'
                          for side in ("top", "left", "bottom", "right"))
        self.body.append(
            f'<w:tbl><w:tblPr><w:tblW w:w="{self.TEXT_W}" w:type="dxa"/><w:tblLayout w:type="fixed"/>'
            f'<w:tblBorders>{borders}</w:tblBorders>'
            f'<w:tblCellMar><w:top w:w="180" w:type="dxa"/><w:left w:w="{pad}" w:type="dxa"/>'
            f'<w:bottom w:w="100" w:type="dxa"/><w:right w:w="{pad}" w:type="dxa"/></w:tblCellMar></w:tblPr>'
            f'<w:tblGrid><w:gridCol w:w="{self.TEXT_W}"/></w:tblGrid>'
            f'<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:tcW w:w="{self.TEXT_W}" w:type="dxa"/>'
            f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/></w:tcPr>{cell}</w:tc></w:tr></w:tbl>')
        self.para("", None, '<w:spacing w:before="0" w:after="0" w:line="220" w:lineRule="exact"/>')

    def build_notebook(self, blocks: list[tuple], course: str) -> None:
        for item in notebook_layout(blocks):
            if item[0] == "cover":
                self._title_block(item[1], course, 1, False)
            elif item[0] == "sec":
                self._title_block(item[1], course, 2, not item[2], kicker=not item[2])
            elif item[0] == "box":
                self._card(*item[1:])
            else:
                self.build([item[1]])

    def save(self, out: Path, title: str, course: str) -> None:
        footer_rid = self.rel("http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer", "footer1.xml")
        sect = (f'<w:sectPr><w:footerReference w:type="default" r:id="{footer_rid}"/>'
                '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1247" w:right="1247" w:bottom="1247" w:left="1247" '
                'w:header="709" w:footer="567" w:gutter="0"/></w:sectPr>')
        bg = f'<w:background w:color="{NB["paper"]}"/>' if self.notebook else ""
        document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {W_NS}>{bg}<w:body>'
                    f'{"".join(self.body)}{sect}</w:body></w:document>')
        footer = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {W_NS}><w:p><w:pPr><w:pStyle w:val="Footer"/>'
                  f'<w:tabs><w:tab w:val="right" w:pos="9356"/></w:tabs></w:pPr>'
                  f'<w:r><w:t xml:space="preserve">{x(course)}</w:t></w:r><w:r><w:tab/></w:r>'
                  f'<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
                  f'<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>'
                  f'</w:p></w:ftr>')
        rels = "".join(
            f'<Relationship Id="{rid}" Type="{kind}" Target="{x(target)}"' + (' TargetMode="External"' if ext else "") + "/>"
            for rid, kind, target, ext in self.rels)
        rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>'
                '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>'
                f'{rels}</Relationships>')
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml", CONTENT_TYPES)
            z.writestr("_rels/.rels", ROOT_RELS)
            z.writestr("docProps/core.xml", CORE % {"title": x(title)})
            z.writestr("word/document.xml", document)
            z.writestr("word/styles.xml", styles_xml(self.hand_font if self.notebook else None, self.cjk))
            z.writestr("word/numbering.xml", numbering_xml(self.nums))
            z.writestr("word/settings.xml", SETTINGS.replace("<w:defaultTabStop", "<w:displayBackgroundShape/><w:defaultTabStop")
                       if self.notebook else SETTINGS)
            z.writestr("word/footer1.xml", footer)
            z.writestr("word/_rels/document.xml.rels", rels)
            for name, data in self.media:
                z.writestr(f"word/media/{name}", data)


CONTENT_TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                 '<Default Extension="xml" ContentType="application/xml"/>'
                 '<Default Extension="png" ContentType="image/png"/><Default Extension="jpeg" ContentType="image/jpeg"/>'
                 '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                 '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
                 '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
                 '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
                 '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
                 '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
                 '</Types>')
ROOT_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
             '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
             '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
             '</Relationships>')
CORE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>%(title)s</dc:title><dc:creator>EzStudy</dc:creator>'
        '</cp:coreProperties>')
SETTINGS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:defaultTabStop w:val="420"/><w:compat><w:compatSetting w:name="compatibilityMode" '
            'w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>')


def _style(sid, name, ppr="", rpr="", kind="paragraph", based="Normal", extra=""):
    b = f'<w:basedOn w:val="{based}"/>' if based else ""
    return (f'<w:style w:type="{kind}" w:styleId="{sid}"><w:name w:val="{name}"/>{b}{extra}'
            f'{f"<w:pPr>{ppr}</w:pPr>" if ppr else ""}{f"<w:rPr>{rpr}</w:rPr>" if rpr else ""}</w:style>')


STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
          f'<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="{LATIN}" w:hAnsi="{LATIN}" w:eastAsia="{EAST}" w:cs="{LATIN}"/>'
          f'<w:color w:val="{C["text"]}"/><w:sz w:val="21"/><w:szCs w:val="21"/><w:lang w:val="en-US" w:eastAsia="zh-CN"/></w:rPr></w:rPrDefault>'
          '<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="336" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
          + _style("Normal", "Normal", based=None, extra="<w:qFormat/>")
          + _style("Title", "Title", '<w:spacing w:before="0" w:after="240"/>', '<w:b/><w:sz w:val="40"/>', extra="<w:qFormat/>")
          + _style("Heading1", "heading 1", '<w:keepNext/><w:spacing w:before="360" w:after="120"/><w:outlineLvl w:val="0"/>',
                   '<w:b/><w:sz w:val="28"/>', extra="<w:qFormat/>")
          + _style("Heading2", "heading 2", '<w:keepNext/><w:spacing w:before="240" w:after="80"/><w:outlineLvl w:val="1"/>',
                   '<w:b/><w:sz w:val="23"/>', extra="<w:qFormat/>")
          + _style("Heading3", "heading 3", '<w:keepNext/><w:spacing w:before="200" w:after="60"/><w:outlineLvl w:val="2"/>',
                   f'<w:b/><w:color w:val="{C["muted"]}"/><w:sz w:val="21"/>', extra="<w:qFormat/>")
          + _style("ListParagraph", "List Paragraph", '<w:spacing w:after="40"/><w:ind w:left="420"/>')
          + _style("Quote", "Quote", f'<w:pBdr><w:left w:val="single" w:sz="12" w:space="8" w:color="{C["line"]}"/></w:pBdr>'
                   '<w:ind w:left="240"/>', f'<w:color w:val="{C["muted"]}"/>')
          + _style("Code", "Code", f'<w:shd w:val="clear" w:color="auto" w:fill="{C["surface"]}"/><w:spacing w:after="0" w:line="264" w:lineRule="auto"/>'
                   '<w:ind w:left="120" w:right="120"/>',
                   f'<w:rFonts w:ascii="{CODE_FONT}" w:hAnsi="{CODE_FONT}" w:eastAsia="{EAST}"/><w:sz w:val="18"/>')
          + _style("TableText", "Table Text", '<w:spacing w:before="40" w:after="40" w:line="276" w:lineRule="auto"/>', '<w:sz w:val="19"/>')
          + _style("Spacer", "Spacer", '<w:spacing w:after="60" w:line="120" w:lineRule="exact"/>')
          + _style("Footer", "footer", rpr=f'<w:color w:val="{C["faint"]}"/><w:sz w:val="16"/>')
          + ('<w:style w:type="table" w:styleId="EzTable"><w:name w:val="EzStudy Table"/><w:tblPr>'
             '<w:tblBorders>'
             f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{C["line"]}"/>'
             f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{C["line"]}"/>'
             f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{C["line"]}"/>'
             '</w:tblBorders><w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
             '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>')
          + '</w:styles>')


def styles_xml(hand_font: str | None = None, cjk: bool = True) -> str:
    """The Word styles; with a handwriting font (notebook look) it becomes the body font, a size larger."""
    if not hand_font:
        return STYLES
    f = x(hand_font)
    return (STYLES.replace(f'<w:rFonts w:ascii="{LATIN}" w:hAnsi="{LATIN}" w:eastAsia="{EAST}" w:cs="{LATIN}"/>',
                           f'<w:rFonts w:ascii="{f}" w:hAnsi="{f}" w:eastAsia="{f}" w:cs="{f}"/>', 1)
            .replace(f'<w:color w:val="{C["text"]}"/><w:sz w:val="21"/><w:szCs w:val="21"/>',
                     f'<w:color w:val="{NB["text"]}"/><w:spacing w:val="{10 if cjk else 2}"/><w:sz w:val="23"/><w:szCs w:val="23"/>', 1)
            .replace('w:line="336"', 'w:line="420"', 1))   # 1.75 lines, letters 0.5 pt apart (as the PDF)


def numbering_xml(nums: list[str]) -> str:
    abstract = (
        '<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/>'
        f'<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/>'
        f'<w:pPr><w:ind w:left="420" w:hanging="280"/></w:pPr><w:rPr><w:color w:val="{C["muted"]}"/></w:rPr></w:lvl>'
        f'<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="–"/><w:lvlJc w:val="left"/>'
        f'<w:pPr><w:ind w:left="840" w:hanging="280"/></w:pPr><w:rPr><w:color w:val="{C["muted"]}"/></w:rPr></w:lvl>'
        '</w:abstractNum>'
        '<w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="hybridMultilevel"/>'
        '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/>'
        '<w:pPr><w:ind w:left="420" w:hanging="320"/></w:pPr></w:lvl>'
        f'<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="–"/><w:lvlJc w:val="left"/>'
        f'<w:pPr><w:ind w:left="840" w:hanging="280"/></w:pPr><w:rPr><w:color w:val="{C["muted"]}"/></w:rPr></w:lvl>'
        '</w:abstractNum>')
    insts = "".join(
        f'<w:num w:numId="{k}"><w:abstractNumId w:val="{1 if kind == "decimal" else 0}"/>'
        + ('<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride>' if kind == "decimal" else "")
        + "</w:num>"
        for k, kind in enumerate(nums, 1))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">{abstract}{insts}</w:numbering>')


# ===================================================================== main

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("notes", type=Path, help="Markdown notes")
    parser.add_argument("--pdf", type=Path)
    parser.add_argument("--docx", type=Path)
    parser.add_argument("--html", type=Path, help="also save the print-ready HTML")
    parser.add_argument("--title", help="document title (default: the first # heading)")
    parser.add_argument("--course", help="footer text (default: the title)")
    parser.add_argument("--engine", choices=["auto", "chrome", "reportlab"], default="auto")
    parser.add_argument("--style", choices=STYLES_AVAILABLE, default="notebook",
                        help="notebook (default): paper background, a centred title per section, numbered cards; "
                             "plain: a simple document")
    parser.add_argument("--font", type=Path, metavar="FILE",
                        help="a .ttf/.otf/.woff2 font on this computer to use instead of the built-in handwriting "
                             "font list (embedded in the PDF; never downloaded)")
    parser.add_argument("--preview", type=Path, metavar="DIR",
                        help="render the first pages of the PDF / Word file to PNG here, to look at before sending")
    parser.add_argument("--lint-only", action="store_true", help="only check the Markdown, write nothing")
    args = parser.parse_args(argv)
    if not (args.pdf or args.docx or args.html or args.lint_only):
        parser.error("choose at least one of --pdf, --docx, --html (or --lint-only)")

    try:
        src = args.notes.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: cannot read {args.notes}: {exc}")
        return 1
    blocks = parse_markdown(src, args.notes.resolve().parent)
    problems = lint_markdown(src, blocks)
    for prob in problems:
        print(f"LAYOUT: {prob}")
    if args.lint_only:
        print("layout check: " + ("ok" if not problems else f"{len(problems)} problem(s); fix the notes, then export"))
        return 1 if problems else 0
    first_h = next((plain(b[2]) for b in blocks if b[0] == "h"), args.notes.stem)
    title = args.title or first_h
    course = args.course or title

    with tempfile.TemporaryDirectory(prefix="ezstudy-export-") as tmp:
        work = Path(tmp)
        blocks, notes = render_mermaid(blocks, work)
        for n in notes:
            print(f"NOTE: {n}")
        page = to_html(blocks, title, course, args.style, args.font)
        if args.html:
            args.html.write_text(page, encoding="utf-8")
            print(f"wrote {args.html}")
        status = 0
        if args.pdf:
            args.pdf.parent.mkdir(parents=True, exist_ok=True)
            done = None
            if args.engine in ("auto", "chrome") and pdf_chrome(page, args.pdf.resolve(), work):
                done = "Chrome"
            elif args.engine in ("auto", "reportlab") and pdf_reportlab(blocks, title, course, args.pdf, args.style, args.font):
                done = "reportlab"
            if done:
                print(f"wrote {args.pdf} (engine: {done})")
            else:
                fallback = args.html or args.pdf.with_suffix(".print.html")
                fallback.write_text(page, encoding="utf-8")
                print(f"ERROR: no PDF engine (Chrome/Chromium or reportlab). Wrote {fallback}: open it in a browser "
                      "and print to PDF.")
                status = 1
        if args.docx:
            args.docx.parent.mkdir(parents=True, exist_ok=True)
            if args.style == "notebook":
                doc = Docx(notebook=True, hand_font=find_hand_font()[0], cjk=page_lang(title, blocks) == "zh")
                doc.build_notebook(blocks, course)
            else:
                doc = Docx()
                doc.build(blocks)
            doc.save(args.docx, title, course)
            print(f"wrote {args.docx}")
    if args.preview:
        pngs = preview_pages(args.pdf if args.pdf and args.pdf.exists() else None, args.docx, args.preview)
        if pngs:
            print(f"preview: {len(pngs)} page image(s) in {args.preview}; look at them before sending")
        else:
            print("preview: not available (needs pdftoppm; Word previews also need LibreOffice)")
    return status


if __name__ == "__main__":
    sys.exit(main())
