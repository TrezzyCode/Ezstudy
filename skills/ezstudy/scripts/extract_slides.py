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
    # A form feed or a line "<!-- page N -->" starts a new page.
    chunks = re.split(r"\f|^<!--\s*page\s*\d+\s*-->\s*$", text, flags=re.M | re.I)
    chunks = [c for c in chunks if c.strip()] or [text]
    return [_page_from_text(i, c, [], 0) for i, c in enumerate(chunks, start=1)]


# ---------------------------------------------------------------- pages

def _page_from_text(number: int, text: str, bold: list[str], pictures: int) -> dict:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    title = lines[0] if lines else ""
    body = "\n".join(lines[1:])
    return _page(number, title, body, "", bold, pictures)


def _page(number, title, body, notes, bold, pictures, error: str | None = None) -> dict:
    full = "\n".join(x for x in (title, body, notes) if x)
    lowered = full.lower()
    keywords = sorted({k for k in EXAM_KEYWORDS if k.lower() in lowered})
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


def extract(paths: list[Path]) -> dict:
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
            for term in set(page["bold"]):
                if 2 <= len(term) <= 40:
                    counter[term] += 1
    repeated = [{"term": t, "pages": n} for t, n in counter.most_common(30) if n >= 2]

    return {"schema": "ezstudy.extraction/1", "files": files, "errors": errors,
            "repeated_terms": repeated}


def to_markdown(data: dict) -> str:
    out = ["# Extracted course material", ""]
    for f in data["files"]:
        out.append(f"## [{f['id']}] {f['name']} ({f['page_count']} pages, read with {f['backend']})")
        out.append("")
        for page in f["pages"]:
            out.append(f"### {f['id']} p.{page['page']}: {page['title'] or '(no title)'}")
            if page["unread"]:
                out.append(f"> UNREAD: {page['unread_reason']}")
            if page.get("duplicate_of"):
                out.append(f"> Duplicate of {page['duplicate_of']}")
            if page["exam_keywords"]:
                out.append(f"> Exam keywords: {', '.join(page['exam_keywords'])}")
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
    args = parser.parse_args(argv)

    data = extract(args.files)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "extracted.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (args.out_dir / "extracted.md").write_text(to_markdown(data), encoding="utf-8")
    print(report(data))
    print(f"wrote {args.out_dir / 'extracted.json'} and {args.out_dir / 'extracted.md'}")
    # Exit 0 when at least one file was read, so the workflow can go on with it.
    return 0 if data["files"] else 2


if __name__ == "__main__":
    sys.exit(main())
