#!/usr/bin/env python3
"""Check a knowledge tree and draw it as a knowledge map.

Usage:
    python scripts/knowledge_map.py TREE.json [--extraction OUT/extracted.json] --out-dir OUT

TREE.json follows references/knowledge-tree.md. The script:
  1. checks it: required fields, known ids, no dependency cycles, and (with
     --extraction) that every cited page exists and was actually read;
  2. writes OUT/knowledge-map.mmd   (Mermaid flowchart, for chat and GitHub)
            OUT/knowledge-map.html  (one self-contained page, no network)
  3. prints the Mermaid text and every warning.

Exit code 1 means the tree has errors and nothing was drawn: fix them and run again.
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "templates" / "knowledge-map.html"

TYPES = {"definition", "rule", "algorithm", "comparison", "example", "code"}
LEVELS = {"high", "medium", "low"}
DIFFICULTY = {"easy", "medium", "hard"}
SIGNALS = {"explicit", "inferred"}
QUESTION_TYPES = {"concept", "trace", "calculation", "design", "comparison"}

# Past this many points one diagram stops being readable; the map is split
# into an overview plus one diagram per chapter.
MAX_POINTS_PER_DIAGRAM = 30


def validate(tree: dict, extraction: dict | None) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    for key in ("course", "chapters"):
        if not tree.get(key):
            errors.append(f"missing top-level field {key!r}")
    if errors:
        return errors, warnings

    files = {f.get("id"): f for f in tree.get("source_files", [])}
    pages_by_file: dict[str, dict[int, dict]] = {}
    if extraction:
        for f in extraction.get("files", []):
            pages_by_file[f["id"]] = {p["page"]: p for p in f["pages"]}
            files.setdefault(f["id"], {"id": f["id"], "name": f["name"]})

    ids: dict[str, str] = {}
    points: dict[str, dict] = {}
    for c in tree["chapters"]:
        for node, kind in [(c, "chapter")] + [(t, "topic") for t in c.get("topics", [])]:
            nid = node.get("id")
            if not nid or not node.get("title"):
                errors.append(f"a {kind} is missing 'id' or 'title': {json.dumps(node, ensure_ascii=False)[:80]}")
            elif nid in ids:
                errors.append(f"duplicate id {nid!r}")
            else:
                ids[nid] = kind
        if not c.get("topics"):
            errors.append(f"chapter {c.get('id')!r} has no topics")
        for t in c.get("topics", []):
            if not t.get("points"):
                errors.append(f"topic {t.get('id')!r} has no points")
            for p in t.get("points", []):
                pid = p.get("id")
                where = f"point {pid!r}"
                if not pid or not p.get("title"):
                    errors.append(f"a point is missing 'id' or 'title' in topic {t.get('id')!r}")
                    continue
                if pid in ids:
                    errors.append(f"duplicate id {pid!r}")
                ids[pid] = "point"
                points[pid] = p
                if p.get("type") not in TYPES:
                    errors.append(f"{where}: type must be one of {sorted(TYPES)}")
                if p.get("importance") not in LEVELS:
                    errors.append(f"{where}: importance must be one of {sorted(LEVELS)}")
                elif not p.get("importance_basis"):
                    warnings.append(f"{where}: importance has no importance_basis")
                if p.get("difficulty") is not None and p["difficulty"] not in DIFFICULTY:
                    errors.append(f"{where}: difficulty must be one of {sorted(DIFFICULTY)}")
                if p.get("exam_signal") is not None and p["exam_signal"] not in SIGNALS:
                    errors.append(f"{where}: exam_signal must be one of {sorted(SIGNALS)}")
                bad_q = set(p.get("question_types") or []) - QUESTION_TYPES
                if bad_q:
                    errors.append(f"{where}: question_types must be from {sorted(QUESTION_TYPES)}, "
                                  f"got {sorted(bad_q)}")
                if p.get("keywords") is not None and not isinstance(p["keywords"], list):
                    errors.append(f"{where}: keywords must be a list of strings")
                sources = p.get("sources") or []
                if p.get("supplement"):
                    if sources:
                        warnings.append(f"{where}: marked supplement but also cites pages; check which is true")
                elif not sources:
                    errors.append(f"{where}: no sources. Cite pages, or set \"supplement\": true "
                                  "for content that is not in the material")
                for s in sources:
                    fid = s.get("file")
                    if files and fid not in files:
                        errors.append(f"{where}: cites unknown file {fid!r}")
                    pages = s.get("pages") or []
                    if not pages:
                        errors.append(f"{where}: a source has no pages")
                    if fid in pages_by_file:
                        for n in pages:
                            page = pages_by_file[fid].get(n)
                            if page is None:
                                errors.append(f"{where}: {fid} p.{n} does not exist "
                                              f"(the file has {len(pages_by_file[fid])} pages)")
                            elif page["unread"]:
                                warnings.append(f"{where}: cites {fid} p.{n}, which could not be read "
                                                f"({page['unread_reason']})")

    for pid, p in points.items():
        for dep in p.get("depends_on") or []:
            if dep not in points:
                errors.append(f"point {pid!r} depends on unknown point {dep!r}")

    # Dependency cycles make a study order impossible.
    state: dict[str, int] = {}

    def visit(pid: str, path: list[str]) -> None:
        state[pid] = 1
        for dep in points[pid].get("depends_on") or []:
            if dep not in points:
                continue
            if state.get(dep) == 1:
                cycle = path[path.index(dep):] + [dep] if dep in path else [pid, dep]
                errors.append("dependency cycle: " + " -> ".join(cycle))
            elif dep not in state:
                visit(dep, path + [dep])
        state[pid] = 2

    for pid in points:
        if pid not in state:
            visit(pid, [pid])
    return errors, warnings


# ---------------------------------------------------------------- Mermaid

def _label(text: str) -> str:
    """Quote text for a Mermaid node label."""
    safe = (text.replace("&", "&amp;").replace('"', "#quot;").replace("<", "&lt;")
            .replace(">", "&gt;").replace("\n", " "))
    return f'"{safe}"'


def _mid(raw: str) -> str:
    """Mermaid node ids may only use letters, digits and underscores."""
    return "n_" + "".join(ch if ch.isalnum() and ch.isascii() else "_" for ch in raw)


def _pages(p: dict, multi: bool) -> str:
    parts = []
    for s in p.get("sources") or []:
        pages = ",".join(str(n) for n in s.get("pages") or [])
        parts.append(f"{s.get('file')} p.{pages}" if multi else f"p.{pages}")
    return "; ".join(parts)


CLASSDEFS = [
    "classDef high fill:#fdf1e7,stroke:#b54708,color:#3d2408,stroke-width:1.5px",
    "classDef medium fill:#eef5fc,stroke:#0b6bcb,color:#0d2a4a",
    "classDef low fill:#f6f5f4,stroke:#a39e98,color:#3d3a37",
    "classDef supp fill:#fff6dc,stroke:#8a5a00,color:#3d2b00,stroke-dasharray:4 3",
    "classDef group fill:#fbfaf9,stroke:#d6d3cf,color:#615d59",
    "classDef chapter fill:#ffffff,stroke:#a39e98,color:#1f1e1c",
]


def mermaid_full(tree: dict, chapters: list[dict] | None = None) -> str:
    """Topics are boxes that hold their points; the only arrows are "learn this first".

    Mixing tree edges with dependency edges turns the picture into spaghetti, so
    the hierarchy is shown by containment and the arrows carry one meaning.
    """
    zh = str(tree.get("language", "zh")).startswith("zh")
    supp_word = "补充·待核实" if zh else "supplement · verify"
    multi = len(tree.get("source_files", [])) > 1
    chapters = chapters or tree["chapters"]
    nested = len(chapters) > 1
    lines = ["flowchart LR"]
    deps = []
    for c in chapters:
        indent = "  "
        if nested:
            lines.append(f"  subgraph {_mid(c['id'])}[{_label(c['title'])}]")
            indent = "    "
        for t in c["topics"]:
            lines.append(f"{indent}subgraph {_mid(t['id'])}[{_label(t['title'])}]")
            lines.append(f"{indent}  direction TB")
            for p in t["points"]:
                pid = _mid(p["id"])
                tag = supp_word if p.get("supplement") else _pages(p, multi)
                lines.append(f"{indent}  {pid}[{_label(p['title'] + ' · ' + tag)}]")
                lines.append(f"{indent}  class {pid} {'supp' if p.get('supplement') else p['importance']}")
                for d in p.get("depends_on") or []:
                    deps.append((d, p["id"]))
            lines.append(f"{indent}end")
            lines.append(f"{indent}class {_mid(t['id'])} group")
        if nested:
            lines.append("  end")
            lines.append(f"  class {_mid(c['id'])} chapter")
    shown = {p["id"] for c in chapters for t in c["topics"] for p in t["points"]}
    for d, pid in deps:
        if d in shown:
            lines.append(f"  {_mid(d)} --> {_mid(pid)}")
    lines += ["  " + c for c in CLASSDEFS]
    return "\n".join(lines) + "\n"


def mermaid_overview(tree: dict) -> str:
    """Chapters and topics only, with the number of high-importance points."""
    zh = str(tree.get("language", "zh")).startswith("zh")
    lines = ["flowchart LR"]
    root = _mid("root")
    lines.append(f"  {root}{{{{{_label(tree['course'])}}}}}")
    for c in tree["chapters"]:
        cid = _mid(c["id"])
        lines.append(f"  {cid}[{_label(c['title'])}]")
        lines.append(f"  {root} --> {cid}")
        for t in c["topics"]:
            high = sum(1 for p in t["points"] if p["importance"] == "high")
            note = (f"{len(t['points'])} 个知识点，{high} 个高" if zh
                    else f"{len(t['points'])} points, {high} high")
            tid = _mid(t["id"])
            lines.append(f"  {tid}({_label(t['title'] + ' · ' + note)})")
            lines.append(f"  class {tid} {'high' if high else 'medium'}")
            lines.append(f"  {cid} --> {tid}")
    lines += ["  " + c for c in CLASSDEFS]
    return "\n".join(lines) + "\n"


def render_mermaid(tree: dict) -> list[tuple[str, str]]:
    """Return (file stem, mermaid text) pairs."""
    total = sum(len(t["points"]) for c in tree["chapters"] for t in c["topics"])
    if total <= MAX_POINTS_PER_DIAGRAM:
        return [("knowledge-map", mermaid_full(tree))]
    out = [("knowledge-map", mermaid_overview(tree))]
    for i, c in enumerate(tree["chapters"], start=1):
        out.append((f"knowledge-map-ch{i}", mermaid_full(tree, [c])))
    return out


# ---------------------------------------------------------------- HTML

def render_html(tree: dict, extraction: dict | None) -> str:
    unread = []
    if extraction:
        multi = len(extraction.get("files", [])) > 1
        for f in extraction["files"]:
            for p in f["pages"]:
                if p["unread"]:
                    unread.append(f"{f['name']} p.{p['page']}" if multi else f"p.{p['page']}")
        for err in extraction.get("errors", []):
            unread.append(f"{err['file']} (not read)")
    payload = {"tree": tree, "unread": unread, "generated": dt.date.today().isoformat()}
    blob = json.dumps(payload, ensure_ascii=False)
    # Keep the JSON from closing its own <script> element.
    blob = blob.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    template = TEMPLATE.read_text(encoding="utf-8")
    if "/*EZSTUDY_DATA*/" not in template:
        raise SystemExit(f"template {TEMPLATE} has no /*EZSTUDY_DATA*/ placeholder")
    return template.replace("/*EZSTUDY_DATA*/", blob)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("tree", type=Path)
    parser.add_argument("--extraction", type=Path, help="extracted.json from extract_slides.py")
    parser.add_argument("--out-dir", type=Path, default=Path("ezstudy-out"))
    args = parser.parse_args(argv)

    try:
        tree = json.loads(args.tree.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read {args.tree}: {exc}")
        return 1
    extraction = None
    if args.extraction:
        try:
            extraction = json.loads(args.extraction.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"WARNING: cannot read {args.extraction} ({exc}); page numbers are not checked")

    errors, warnings = validate(tree, extraction)
    for w in warnings:
        print(f"WARNING: {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        print(f"{len(errors)} error(s): nothing was drawn. Fix the tree and run again.")
        return 1

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for stem, text in render_mermaid(tree):
        path = args.out_dir / f"{stem}.mmd"
        path.write_text(text, encoding="utf-8")
        print(f"--- {path}\n{text}")
    html_path = args.out_dir / "knowledge-map.html"
    html_path.write_text(render_html(tree, extraction), encoding="utf-8")
    print(f"wrote {html_path}")
    if not extraction:
        print("NOTE: run with --extraction to check that cited pages exist and were read")
    return 0


if __name__ == "__main__":
    sys.exit(main())
