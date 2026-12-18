#!/usr/bin/env python3
"""Comparison tables and one-page cheat sheets, as Markdown and printable HTML.

  study_sheets.py compare compare.json [--out compare.html] [--md compare.md]
  study_sheets.py cheatsheet sheet.json [--out sheet.html] [--md sheet.md]
  study_sheets.py cheatsheet --tree knowledge-tree.json [--levels high,medium] [--draft-out sheet.json] ...

Every row or item needs a source ("p.3", or tree-style "sources"), or "supplement": true,
which is printed as "supplement · verify". Input formats: references/visual-templates.md.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _common import md_cell, read_json, render_template, write_outputs

MAX_COMPARE_ROWS = 12
MAX_COMPARE_ITEMS = 4
# A4, two columns, 9 pt: about this much text fits on one page.
CHEATSHEET_CHAR_BUDGET = {"zh": 2600, "en": 5200}

T = {
    "zh": {"aspect": "对比项", "source": "来源", "supp": "补充·待核实", "tell": "一句话区分", "pitfalls": "常见混淆",
           "key": "关键差异", "over": "内容约 {n} 字，超过一页 A4 的建议上限 {m} 字；删掉低优先级条目，或拆成两页。"},
    "en": {"aspect": "Aspect", "source": "Source", "supp": "Supplement · verify", "tell": "Tell them apart",
           "pitfalls": "Common mix-ups", "key": "key difference",
           "over": "About {n} characters, over the one-page A4 budget of {m}; drop low-priority items or split the sheet."},
}


def cite(entry: dict, lang: str, multi: bool = False) -> str:
    """Return the citation text for a row or item; '' if it has none."""
    if entry.get("supplement"):
        return T[lang]["supp"]
    if entry.get("source"):
        return str(entry["source"])
    parts = []
    for s in entry.get("sources") or []:
        pages = s.get("pages") or []
        if not pages:
            continue
        span = f"p.{pages[0]}" if len(pages) == 1 else f"p.{pages[0]}–{pages[-1]}" \
            if pages == list(range(pages[0], pages[-1] + 1)) else "p." + ",".join(map(str, pages))
        parts.append(f"{s.get('file')} {span}" if multi else span)
    return "; ".join(parts)


# ------------------------------------------------------------------ compare

def validate_compare(data: dict) -> list[str]:
    errs = []
    items = data.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= MAX_COMPARE_ITEMS:
        errs.append(f"'items' must list 2 to {MAX_COMPARE_ITEMS} things to compare")
        return errs
    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        return errs + ["'rows' must be a non-empty list"]
    if len(rows) > MAX_COMPARE_ROWS:
        errs.append(f"{len(rows)} rows; keep to {MAX_COMPARE_ROWS} (one table, one idea) and split the rest")
    lang = data.get("lang", "zh")
    for k, r in enumerate(rows, 1):
        if not r.get("aspect"):
            errs.append(f"row {k}: needs 'aspect'")
        vals = r.get("values")
        if not isinstance(vals, list) or len(vals) != len(items):
            errs.append(f"row {k}: 'values' needs {len(items)} entries, one per item")
        if not cite(r, lang):
            errs.append(f"row {k} ({r.get('aspect', '?')}): needs 'source' or 'supplement': true")
    return errs


def compare_md(data: dict) -> str:
    lang = data.get("lang", "zh")
    t = T[lang]
    items = data["items"]
    out = [f"### {data.get('title') or ' vs '.join(items)}", ""]
    out.append(f"| {t['aspect']} | " + " | ".join(md_cell(i) for i in items) + f" | {t['source']} |")
    out.append("|---|" + "---|" * len(items) + "---|")
    for r in data["rows"]:
        aspect = f"**{md_cell(r['aspect'])}**" if r.get("key") else md_cell(r["aspect"])
        out.append(f"| {aspect} | " + " | ".join(md_cell(v) for v in r["values"]) + f" | {md_cell(cite(r, lang))} |")
    if any(r.get("key") for r in data["rows"]):
        out += ["", f"**{t['key']}** = " + ("最常考的区别" if lang == "zh" else "the difference most often examined")]
    for field, label in (("tell_apart", t["tell"]), ("pitfalls", t["pitfalls"])):
        if data.get(field):
            out += ["", f"**{label}**", ""] + [f"- {x}" for x in data[field]]
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ cheat sheet

def validate_cheatsheet(data: dict) -> list[str]:
    errs = []
    sections = data.get("sections")
    if not isinstance(sections, list) or not sections:
        return ["'sections' must be a non-empty list"]
    lang = data.get("lang", "zh")
    for i, sec in enumerate(sections, 1):
        if not sec.get("heading"):
            errs.append(f"section {i}: needs 'heading'")
        items = sec.get("items")
        if not isinstance(items, list) or not items:
            errs.append(f"section {i}: needs a non-empty 'items' list")
            continue
        for j, it in enumerate(items, 1):
            if not (it.get("term") or it.get("text") or it.get("code")):
                errs.append(f"section {i} item {j}: needs 'term', 'text' or 'code'")
            if not cite(it, lang):
                errs.append(f"section {i} item {j} ({it.get('term', '?')}): needs 'source' or 'supplement': true")
            if it.get("level") not in (None, "high", "medium", "low"):
                errs.append(f"section {i} item {j}: level must be high, medium or low")
    return errs


def cheatsheet_from_tree(tree: dict, levels: set[str]) -> dict:
    """Draft a cheat sheet: one section per topic, the points at the chosen levels, in tree order."""
    multi = len(tree.get("source_files", [])) > 1
    lang = tree.get("language", "zh")
    sections = []
    for ch in tree.get("chapters", []):
        for tp in ch.get("topics", []):
            items = []
            for p in tp.get("points", []):
                if p.get("importance") not in levels:
                    continue
                item = {"term": p["title"], "text": p.get("summary", ""), "level": p.get("importance")}
                if p.get("supplement"):
                    item["supplement"] = True
                else:
                    item["source"] = cite(p, lang, multi)
                items.append(item)
            if items:
                sections.append({"heading": tp["title"], "items": items})
    return {"title": tree.get("course", ""), "subtitle": "", "lang": lang, "sections": sections,
            "draft": True}


def sheet_chars(data: dict) -> int:
    n = len(data.get("title", "")) + len(data.get("subtitle", ""))
    for sec in data["sections"]:
        n += len(sec.get("heading", "")) + 6
        for it in sec["items"]:
            n += sum(len(str(it.get(k, ""))) for k in ("term", "text", "code")) + 8
    return n


def cheatsheet_md(data: dict) -> str:
    lang = data.get("lang", "zh")
    out = [f"## {data.get('title', '')}"]
    if data.get("subtitle"):
        out.append(f"_{data['subtitle']}_")
    for sec in data["sections"]:
        out += ["", f"### {sec['heading']}", ""]
        for it in sec["items"]:
            mark = "★ " if it.get("level") == "high" else ""
            line = f"- {mark}**{it['term']}**" if it.get("term") else "- "
            if it.get("text"):
                line += ("：" if lang == "zh" else ": ") + it["text"] if it.get("term") else it["text"]
            line += f" `{cite(it, lang)}`"
            out.append(line)
            if it.get("code"):
                out += ["", "  ```", *("  " + c for c in it["code"].splitlines()), "  ```"]
    out += ["", "★ = " + ("高优先级" if lang == "zh" else "high priority")]
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ main

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="kind", required=True)
    pc = sub.add_parser("compare")
    pc.add_argument("data", type=Path)
    ps = sub.add_parser("cheatsheet")
    ps.add_argument("data", type=Path, nargs="?")
    ps.add_argument("--tree", type=Path, help="draft from a knowledge tree instead of a sheet JSON")
    ps.add_argument("--levels", default="high,medium", help="importance levels to include from --tree")
    ps.add_argument("--draft-out", type=Path, help="save the drafted sheet JSON for editing")
    for p in (pc, ps):
        p.add_argument("--out", type=Path)
        p.add_argument("--md", type=Path)
    args = parser.parse_args(argv)

    if args.kind == "compare":
        data = read_json(args.data)
        errs = validate_compare(data)
        template, md_fn = "compare.html", compare_md
    else:
        if args.tree:
            data = cheatsheet_from_tree(read_json(args.tree), {x.strip() for x in args.levels.split(",")})
            if args.draft_out:
                args.draft_out.parent.mkdir(parents=True, exist_ok=True)
                args.draft_out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                print(f"wrote {args.draft_out} (edit it, then run: study_sheets.py cheatsheet {args.draft_out})")
        elif args.data:
            data = read_json(args.data)
        else:
            parser.error("give a sheet JSON or --tree")
        errs = validate_cheatsheet(data)
        template, md_fn = "cheatsheet.html", cheatsheet_md
    if errs:
        for e in errs:
            print(f"ERROR: {e}")
        print(f"{len(errs)} error(s): nothing was drawn.")
        return 1
    data.setdefault("lang", "zh")
    lang = data["lang"] if data["lang"] in T else "zh"
    data["lang"] = lang
    # Resolve citations once so the page and the Markdown say the same thing.
    rows = data.get("rows") or [it for sec in data.get("sections", []) for it in sec["items"]]
    for r in rows:
        r["cite"] = cite(r, lang)
        r["is_supp"] = bool(r.get("supplement"))
    if args.kind == "cheatsheet":
        n, budget = sheet_chars(data), CHEATSHEET_CHAR_BUDGET[lang]
        if n > budget:
            print("WARNING: " + T[lang]["over"].format(n=n, m=budget))
    html = render_template(template, data) if args.out else None
    write_outputs(html, md_fn(data), args.out, args.md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
