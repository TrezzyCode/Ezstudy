#!/usr/bin/env python3
"""Extract course material (PDF, PPTX, TXT, MD) page by page, keeping page numbers.

Usage:
    python scripts/extract_slides.py FILE [FILE ...] --out-dir OUT

Writes:
    OUT/extracted.json  every page: title, text, speaker notes, emphasis signals
    OUT/extracted.md    the same text with page markers, for reading
and prints a short report (pages read, pages that could not be read,
pages with exam signals).

Runs on the Python standard library alone. PPTX is parsed straight from its
XML. PDF uses pdfplumber, then pypdf, then the `pdftotext` command, whichever
is available first. Nothing is sent over the network.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

# A page with fewer characters than this is reported as unread: it is most
# likely a scanned page or a slide whose text lives inside an image.
MIN_PAGE_CHARS = 20

# Words that teachers use to flag exam content. Matching is case-insensitive.
EXAM_KEYWORDS = [
    "重点", "考试", "考点", "必考", "常考", "会考", "都考", "考过", "注意", "易错", "记住",
    "掌握", "期末", "期中",
    "important", "exam", "midterm", "final", "remember", "key point", "note:",
    "must know", "will be tested", "warning", "pitfall", "common mistake",
]



def has_keyword(keyword: str, lowered: str) -> bool:
    """Chinese keywords match anywhere; English ones as whole words, so "exam" finds
    "exams" and "examined" but not "example", and "final" not "finally"."""
    k = keyword.lower()
    if not k.isascii():
        return k in lowered
    pattern = r"(?<![a-z])" + re.escape(k) + r"(?:s|es|ed|ined|ination|inations)?(?![a-z])"
    return re.search(pattern, lowered) is not None


# A full worked example on a page is a priority signal.
EXAMPLE_WORDS = ["例题", "例子", "示例", "练习", "习题", "example", "exercise", "worked", "e.g.", "practice"]
# Titles of summary or review slides: what reappears there is what the teacher stresses.
SUMMARY_WORDS = ["小结", "总结", "回顾", "复习", "要点", "summary", "recap", "review", "key takeaways"]

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}


class ExtractError(Exception):
    """A file could not be read at all. The message says what to do instead."""


# ---------------------------------------------------------------- PPTX

def _rels(zf: zipfile.ZipFile, part: str) -> dict[str, str]:
    """Map relationship ids to absolute part names for one part."""
    folder, name = part.rsplit("/", 1)
    rels_name = f"{folder}/_rels/{name}.rels"
    if rels_name not in zf.namelist():
        return {}
    root = ET.fromstring(zf.read(rels_name))
    out = {}
    for rel in root.findall("rel:Relationship", NS):
        target = rel.get("Target", "")
        if rel.get("TargetMode") == "External":
            continue
        parts = (folder + "/" + target).split("/") if not target.startswith("/") else target[1:].split("/")
        stack: list[str] = []
        for piece in parts:
            if piece == "..":
                if stack:
                    stack.pop()
            elif piece and piece != ".":
                stack.append(piece)
        out[rel.get("Id", "")] = "/".join(stack)
    return out


def _paragraphs(element: ET.Element) -> list[tuple[str, list[str]]]:
    """Return (paragraph text, bold runs) for every a:p under element."""
    result = []
    for para in element.iter(f"{{{NS['a']}}}p"):
        text_parts, bold = [], []
        for run in para.iter():
            if run.tag == f"{{{NS['a']}}}r":
                t = run.find("a:t", NS)
                if t is None or not t.text:
                    continue
                text_parts.append(t.text)
                rpr = run.find("a:rPr", NS)
                if rpr is not None and rpr.get("b") in ("1", "true"):
                    bold.append(t.text.strip())
            elif run.tag == f"{{{NS['a']}}}fld":
                t = run.find("a:t", NS)
                if t is not None and t.text:
                    text_parts.append(t.text)
        line = "".join(text_parts).strip()
        if line:
            result.append((line, [b for b in bold if b]))
    return result


def _slide_text(root: ET.Element) -> tuple[str, str, list[str], int]:
    """Return title, body text, bold phrases and picture count of one slide."""
    title, body, bold = "", [], []
    for shape in root.iter(f"{{{NS['p']}}}sp"):
        ph = shape.find("p:nvSpPr/p:nvPr/p:ph", NS)
        is_title = ph is not None and ph.get("type") in ("title", "ctrTitle")
        tx = shape.find("p:txBody", NS)
        if tx is None:
            continue
        paras = _paragraphs(tx)
        if is_title and not title:
            title = " ".join(p for p, _ in paras)
            continue
        for line, b in paras:
            body.append(line)
            bold.extend(b)
    # Tables live in graphic frames, not in p:sp.
    for frame in root.iter(f"{{{NS['p']}}}graphicFrame"):
        for row in frame.iter(f"{{{NS['a']}}}tr"):
            cells = []
            for cell in row.findall("a:tc", NS):
                cells.append(" ".join(p for p, _ in _paragraphs(cell)))
            if any(cells):
                body.append(" | ".join(cells))
    pictures = sum(1 for _ in root.iter(f"{{{NS['p']}}}pic"))
    return title, "\n".join(body), bold, pictures


def extract_pptx(path: Path) -> list[dict]:
    try:
        zf = zipfile.ZipFile(path)
    except zipfile.BadZipFile as exc:
        raise ExtractError(f"{path.name} is not a valid .pptx file ({exc}). "
                           "Ask the user to export it to PDF or paste the slide text.") from exc
    with zf:
        pres = "ppt/presentation.xml"
        if pres not in zf.namelist():
            raise ExtractError(f"{path.name} has no ppt/presentation.xml. "
                               "If it is an old .ppt file, ask the user to save it as .pptx or PDF.")
        rels = _rels(zf, pres)
        root = ET.fromstring(zf.read(pres))
        slide_parts = [rels.get(s.get(f"{{{NS['r']}}}id", ""), "")
                       for s in root.findall("p:sldIdLst/p:sldId", NS)]
        pages = []
        for number, part in enumerate(slide_parts, start=1):
            if part not in zf.namelist():
                pages.append(_page(number, "", "", "", [], 0, f"slide part {part!r} is missing"))
                continue
            slide = ET.fromstring(zf.read(part))
            title, body, bold, pictures = _slide_text(slide)
            notes = ""
            for target in _rels(zf, part).values():
                if "notesSlide" in target and target in zf.namelist():
                    note_root = ET.fromstring(zf.read(target))
                    lines = []
                    for shape in note_root.iter(f"{{{NS['p']}}}sp"):
                        ph = shape.find("p:nvSpPr/p:nvPr/p:ph", NS)
                        if ph is not None and ph.get("type") == "body":
                            lines += [p for p, _ in _paragraphs(shape)]
                    notes = "\n".join(lines)
            pages.append(_page(number, title, body, notes, bold, pictures))
        return pages


# ---------------------------------------------------------------- PDF

def extract_pdf(path: Path) -> tuple[list[dict], str]:
    """Return pages and the name of the backend that read them."""
    try:
        import pdfplumber  # type: ignore
    except ImportError:
        pdfplumber = None
    if pdfplumber is not None:
        pages = []
        with pdfplumber.open(str(path)) as pdf:
            for number, page in enumerate(pdf.pages, start=1):
                text = page.extract_text() or ""
                bold = _pdf_bold_phrases(page)
                pictures = len(page.images)
                pages.append(_page_from_text(number, text, bold, pictures))
        return pages, "pdfplumber"
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError:
        PdfReader = None
    if PdfReader is not None:
        reader = PdfReader(str(path))
        pages = [_page_from_text(i, p.extract_text() or "", [], 0)
                 for i, p in enumerate(reader.pages, start=1)]
        return pages, "pypdf"
    if shutil.which("pdftotext"):
        raw = subprocess.run(["pdftotext", "-layout", str(path), "-"],
                             capture_output=True, text=True, check=False)
        if raw.returncode == 0:
            chunks = raw.stdout.split("\f")
            if chunks and not chunks[-1].strip():
                chunks = chunks[:-1]
            return [_page_from_text(i, t, [], 0) for i, t in enumerate(chunks, start=1)], "pdftotext"
    raise ExtractError(
        "No PDF reader is available (pdfplumber, pypdf or pdftotext). "
        "Try `pip install pdfplumber`; if that is not possible, read the PDF attachment "
        "directly or ask the user to paste the text.")


def _pdf_bold_phrases(page) -> list[str]:
    """Group consecutive bold characters on a pdfplumber page into phrases."""
    phrases, current, last_top = [], [], None
    for ch in page.chars:
        is_bold = "bold" in (ch.get("fontname") or "").lower()
        same_line = last_top is not None and abs(ch["top"] - last_top) < 2
        if is_bold and (same_line or not current):
            current.append(ch["text"])
        else:
            if current:
                phrases.append("".join(current).strip())
            current = [ch["text"]] if is_bold else []
        last_top = ch["top"]
    if current:
        phrases.append("".join(current).strip())
    return [p for p in phrases if len(p) >= 2]


# ---------------------------------------------------------------- text

def extract_text_file(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8", errors="replace")
    # A line "--- p.N ---" or "<!-- page N -->" starts page N; a form feed starts the next page.
    marker = re.compile(r"^(?:<!--\s*page\s*(\d+)\s*-->|-{3,}\s*p\.?\s*(\d+)\s*-{3,})\s*$", re.M | re.I)
    pages, number, start = [], 1, 0
    pieces: list[tuple[int, str]] = []
    for m in marker.finditer(text):
        pieces.append((number, text[start:m.start()]))
        number = int(m.group(1) or m.group(2))
        start = m.end()
    pieces.append((number, text[start:]))
    for declared, chunk in pieces:
        for offset, part in enumerate(chunk.split("\f")):
            if part.strip():
                pages.append(_page_from_text(declared + offset, part, [], 0))
    return pages or [_page_from_text(1, text, [], 0)]


# ---------------------------------------------------------------- pages

def _page_from_text(number: int, text: str, bold: list[str], pictures: int) -> dict:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    title = lines[0] if lines else ""
    body = "\n".join(lines[1:])
    return _page(number, title, body, "", bold, pictures)


def _page(number, title, body, notes, bold, pictures, error: str | None = None) -> dict:
    full = "\n".join(x for x in (title, body, notes) if x)
    lowered = full.lower()
    keywords = sorted({k for k in EXAM_KEYWORDS if has_keyword(k, lowered)})
    chars = len(re.sub(r"\s", "", title + body))
    unread_reason = error
    if unread_reason is None and chars < MIN_PAGE_CHARS:
        unread_reason = ("text is inside images (OCR needed)" if pictures
                         else "no extractable text (scanned page or blank)")
    return {
        "page": number,
        "title": title,
        "text": body,
        "notes": notes,
        "bold": sorted(set(bold)),
        "exam_keywords": keywords,
        "pictures": pictures,
        "chars": chars,
        "unread": unread_reason is not None,
        "unread_reason": unread_reason,
    }


def _normalise(text: str) -> str:
    return re.sub(r"\W+", "", text.lower())


def extract(paths: list[Path], path_map: dict[str, Path] | None = None) -> dict:
    files, errors = [], []
    for index, path in enumerate(paths, start=1):
        file_id = f"s{index}"
        suffix = path.suffix.lower()
        backend = "stdlib"
        try:
            if not path.exists():
                raise ExtractError(f"{path} does not exist.")
            if suffix == ".pptx":
                pages = extract_pptx(path)
            elif suffix == ".pdf":
                pages, backend = extract_pdf(path)
            elif suffix in (".txt", ".md", ".markdown"):
                pages = extract_text_file(path)
            elif suffix == ".ppt":
                raise ExtractError(f"{path.name} is an old .ppt file. Ask the user to save it as .pptx or PDF.")
            else:
                raise ExtractError(f"{path.name}: unsupported type {suffix!r}. Supported: .pdf .pptx .txt .md")
        except ExtractError as exc:
            errors.append({"file": path.name, "id": file_id, "error": str(exc)})
            continue
        except Exception as exc:  # a damaged file must not stop the other files
            errors.append({"file": path.name, "id": file_id,
                           "error": f"{type(exc).__name__}: {exc}. Ask the user to export it "
                                    "to PDF or paste the text."})
            continue
        if path_map is not None:
            path_map[file_id] = path
        files.append({"id": file_id, "name": path.name, "kind": suffix[1:], "backend": backend,
                      "page_count": len(pages), "pages": pages})

    # Pages repeated across files (the same slide in two decks) point at the first copy.
    seen: dict[str, str] = {}
    for f in files:
        for page in f["pages"]:
            key = hashlib.sha1(_normalise(page["title"] + page["text"]).encode()).hexdigest()
            ref = f"{f['id']} p.{page['page']}"
            if page["chars"] >= MIN_PAGE_CHARS and key in seen:
                page["duplicate_of"] = seen[key]
            else:
                seen.setdefault(key, ref)

    # Bold phrases and titles that recur on several pages are a priority signal.
    counter: Counter[str] = Counter()
    for f in files:
        for page in f["pages"]:
            for term in sorted(set(page["bold"])):
                if 2 <= len(term) <= 40:
                    counter[term] += 1
    # Sort by count, then term, so ties come out in the same order on every run.
    ranked = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:30]
    repeated = [{"term": t, "pages": n} for t, n in ranked if n >= 2]

    frequent = {t["term"] for t in repeated if t["pages"] >= 3}
    for f in files:
        for page in f["pages"]:
            page["signals"] = page_signals(page, frequent)

    return {"schema": "ezstudy.extraction/2", "files": files, "errors": errors,
            "repeated_terms": repeated}


def page_signals(page: dict, frequent_terms: set[str]) -> dict:
    """Score how strongly a page looks examinable, and say why.

    This is a hint for the model, not a verdict: the knowledge tree decides
    importance per point and states its basis.
    """
    text = "\n".join((page["title"], page["text"], page["notes"])).lower()
    title = page["title"].lower()
    reasons, score = [], 0
    if page["exam_keywords"]:
        score += 3
        reasons.append("exam words: " + ", ".join(page["exam_keywords"]))
    examples = [w for w in EXAMPLE_WORDS if w in text]
    if examples:
        score += 2
        reasons.append("worked example or exercise")
    if any(w in title for w in SUMMARY_WORDS):
        score += 1
        reasons.append("summary or review slide")
    hot = sorted(t for t in page["bold"] if t in frequent_terms)
    if hot:
        score += 1
        reasons.append("terms repeated on 3+ pages: " + ", ".join(hot))
    elif page["bold"]:
        score += 1
        reasons.append("bold text")
    hint = "high" if score >= 3 else "medium" if score >= 1 else "low"
    return {"score": score, "hint": hint, "reasons": reasons}


def _to_pdf(path: Path, workdir: Path) -> Path | None:
    """Return a PDF of the file: itself, or a LibreOffice conversion of a PPTX."""
    if path.suffix.lower() == ".pdf":
        return path
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return None
    try:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(workdir), str(path)],
                       capture_output=True, check=True, timeout=180)
    except (subprocess.SubprocessError, OSError):
        return None
    out = workdir / (path.stem + ".pdf")
    return out if out.exists() else None


def _render_page(pdf: Path, number: int, target: Path) -> bool:
    """Render one PDF page to PNG with pdftoppm, or pypdfium2 as a fallback."""
    # 110 dpi keeps slide text legible for visual reading at a modest file size.
    dpi = 110
    if shutil.which("pdftoppm"):
        stem = target.with_suffix("")
        run = subprocess.run(["pdftoppm", "-f", str(number), "-l", str(number), "-r", str(dpi),
                              "-png", "-singlefile", str(pdf), str(stem)], capture_output=True)
        return run.returncode == 0 and target.exists()
    try:
        import pypdfium2  # type: ignore
    except ImportError:
        return False
    doc = pypdfium2.PdfDocument(str(pdf))
    doc[number - 1].render(scale=dpi / 72).to_pil().save(target)
    return target.exists()


def _ocr(image: Path) -> str:
    try:
        import pytesseract  # type: ignore
        from PIL import Image  # type: ignore
    except ImportError:
        return ""
    if not shutil.which("tesseract"):
        return ""
    try:
        return pytesseract.image_to_string(Image.open(image), lang="chi_sim+eng")
    except Exception:
        try:
            return pytesseract.image_to_string(Image.open(image))
        except Exception:
            return ""


def render_unread(data: dict, paths: dict[str, Path], out_dir: Path) -> list[str]:
    """Save unread pages as images so the model can read them visually; OCR them when possible.

    Returns notes for the report. Pages stay listed as unread unless OCR found text.
    """
    notes = []
    image_dir = out_dir / "unread-pages"
    for f in data["files"]:
        unread = [p for p in f["pages"] if p["unread"]]
        if not unread:
            continue
        image_dir.mkdir(parents=True, exist_ok=True)
        pdf = _to_pdf(paths[f["id"]], image_dir)
        if pdf is None:
            notes.append(f"[{f['id']}] cannot render unread pages (needs LibreOffice for PPTX); "
                         "ask the user what those slides show")
            continue
        for page in unread:
            target = image_dir / f"{f['id']}-p{page['page']}.png"
            if not _render_page(pdf, page["page"], target):
                notes.append(f"[{f['id']}] p.{page['page']}: could not render (needs pdftoppm or pypdfium2)")
                continue
            page["image"] = str(target.relative_to(out_dir))
            text = _ocr(target).strip()
            if len(re.sub(r"\s", "", text)) >= MIN_PAGE_CHARS:
                page.update(_page_from_text(page["page"], text, [], page["pictures"]))
                page.update({"image": str(target.relative_to(out_dir)), "ocr": True})
        if pdf != paths[f["id"]]:
            pdf.unlink(missing_ok=True)
    return notes


def to_markdown(data: dict) -> str:
    out = ["# Extracted course material", ""]
    for f in data["files"]:
        out.append(f"## [{f['id']}] {f['name']} ({f['page_count']} pages, read with {f['backend']})")
        out.append("")
        for page in f["pages"]:
            out.append(f"### {f['id']} p.{page['page']}: {page['title'] or '(no title)'}")
            if page["unread"]:
                out.append(f"> UNREAD: {page['unread_reason']}")
            if page.get("image"):
                out.append(f"> Page image for visual reading: {page['image']}")
            if page.get("ocr"):
                out.append("> Text below was read by OCR: check it against the page image")
            if page.get("duplicate_of"):
                out.append(f"> Duplicate of {page['duplicate_of']}")
            sig = page.get("signals")
            if sig and sig["reasons"]:
                out.append(f"> Priority hint: {sig['hint']} ({'; '.join(sig['reasons'])})")
            if page["bold"]:
                out.append(f"> Bold: {'; '.join(page['bold'])}")
            if page["text"]:
                out.append(page["text"])
            if page["notes"]:
                out.append(f"Speaker notes: {page['notes']}")
            out.append("")
    for err in data["errors"]:
        out.append(f"> ERROR [{err['id']}] {err['file']}: {err['error']}")
    return "\n".join(out) + "\n"


def report(data: dict) -> str:
    lines = []
    for f in data["files"]:
        unread = [p["page"] for p in f["pages"] if p["unread"]]
        signal = [p["page"] for p in f["pages"] if p["exam_keywords"]]
        lines.append(f"[{f['id']}] {f['name']}: {f['page_count']} pages via {f['backend']}")
        lines.append(f"    unread pages: {unread or 'none'}")
        lines.append(f"    pages with exam keywords: {signal or 'none'}")
    for err in data["errors"]:
        lines.append(f"[{err['id']}] {err['file']}: NOT READ. {err['error']}")
    if data["repeated_terms"]:
        top = ", ".join(f"{t['term']} ({t['pages']})" for t in data["repeated_terms"][:10])
        lines.append(f"repeated bold terms: {top}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--out-dir", type=Path, default=Path("ezstudy-out"))
    parser.add_argument("--no-render", action="store_true",
                        help="do not save unread pages as images")
    args = parser.parse_args(argv)

    path_map: dict[str, Path] = {}
    data = extract(args.files, path_map)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    notes = [] if args.no_render else render_unread(data, path_map, args.out_dir)
    (args.out_dir / "extracted.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (args.out_dir / "extracted.md").write_text(to_markdown(data), encoding="utf-8")
    print(report(data))
    for note in notes:
        print(note)
    print(f"wrote {args.out_dir / 'extracted.json'} and {args.out_dir / 'extracted.md'}")
    # Exit 0 when at least one file was read, so the workflow can go on with it.
    return 0 if data["files"] else 2


if __name__ == "__main__":
    sys.exit(main())
