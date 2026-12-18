#!/usr/bin/env python3
"""Turn a knowledge tree into an exam priority list, optionally re-ranked by past papers.

Usage:
    python scripts/priority_list.py TREE.json [--extraction OUT/extracted.json]
        [--past-papers PAST/extracted.json] --out OUT/priority-list.md [--tree-out OUT/knowledge-tree.json]

Past papers are read with extract_slides.py into their own folder first:
    python scripts/extract_slides.py past-2024.pdf --out-dir PAST

The list keeps "stated in the material" apart from "inferred", orders points
in cram order (high and easy first, then high and hard, then the rest), and
reports every change that past papers caused. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from knowledge_map import validate  # noqa: E402

RANK = {"high": 0, "medium": 1, "low": 2}
DIFF = {"easy": 0, "medium": 1, "hard": 2, None: 1}

LABELS = {
    "zh": {
        "title": "考点优先级清单", "explicit": "材料明确要求", "inferred": "推断可能考",
        "supp": "材料之外的补充（请核实）", "cols": ["#", "知识点", "重要度", "难度", "常见题型", "来源", "依据"],
        "imp": {"high": "高", "medium": "中", "low": "低"}, "diff": {"easy": "易", "medium": "中", "hard": "难", None: "—"},
        "q": {"concept": "概念简答", "trace": "代码跟踪", "calculation": "手算", "design": "设计", "comparison": "对比"},
        "changes": "往年题带来的变化", "nochange": "往年题没有改变排序。",
        "promoted": "{old} → 高：往年题 {hits} 出现", "confirmed": "已是高，往年题 {hits} 再次出现",
        "disclaimer": "> 重要度是根据材料信号推断的，不保证押中考点；最终以老师的要求为准。补充往年题或考试范围能让排序更准。",
        "order": "排序：先攻高重要度且容易得分的，再处理高重要度但难的，最后是其余内容。",
        "supp_cell": "补充",
    },
    "en": {
        "title": "Exam priority list", "explicit": "Stated in the material", "inferred": "Inferred",
        "supp": "Supplements beyond the material (verify)", "cols": ["#", "Point", "Importance", "Difficulty", "Question types", "Source", "Basis"],
        "imp": {"high": "High", "medium": "Medium", "low": "Low"}, "diff": {"easy": "Easy", "medium": "Medium", "hard": "Hard", None: "—"},
        "q": {"concept": "Short answer", "trace": "Code tracing", "calculation": "Hand calculation", "design": "Design", "comparison": "Compare"},
        "changes": "Changes from past papers", "nochange": "Past papers did not change the order.",
        "promoted": "{old} → High: appears in past paper {hits}", "confirmed": "Already high; past paper {hits} confirms it",
        "disclaimer": "> Importance is inferred from signals in the material and does not predict the exam. Your teacher's instructions take precedence. Past papers or the exam scope make this list more accurate.",
        "order": "Order: high importance and easy to score first, then high and hard, then the rest.",
        "supp_cell": "Supplement",
    },
}


def _norm(text: str) -> str:
    return re.sub(r"[\s\W_]+", "", text.lower())


def _points(tree: dict) -> list[dict]:
    return [p for c in tree["chapters"] for t in c["topics"] for p in t["points"]]


def apply_past_papers(tree: dict, past: dict, lang: str = "zh") -> list[tuple[str, tuple]]:
    """Promote points whose title or keywords appear in past papers. Returns (title, note) changes."""
    pages = []
    for f in past.get("files", []):
        for p in f["pages"]:
            text = _norm("\n".join((p["title"], p["text"], p["notes"])))
            if text:
                pages.append((f"{f['name']} p.{p['page']}", text))
    changes = []
    for point in _points(tree):
        terms = {_norm(t) for t in [point["title"], *(point.get("keywords") or [])]}
        terms = {t for t in terms if len(t) >= 2}
        hits = [ref for ref, text in pages if any(t in text for t in terms)]
        if not hits:
            continue
        point["past_paper_hits"] = hits
        ref = ", ".join(hits[:3]) + (" …" if len(hits) > 3 else "")
        kind = "confirmed" if point["importance"] == "high" else "promoted"
        changes.append((point["title"], (kind, point["importance"], ref)))
        # A past paper is evidence the topic is examined: it counts as explicit.
        point["importance"] = "high"
        if not point.get("supplement"):
            point["exam_signal"] = "explicit"
        note = f"往年题 {ref}" if lang == "zh" else f"past paper {ref}"
        point["importance_basis"] = "; ".join(x for x in (point.get("importance_basis"), note) if x)
    return changes


def _cite(point: dict, multi: bool, files: dict) -> str:
    out = []
    for s in point.get("sources") or []:
        pages = ", ".join(str(n) for n in s.get("pages") or [])
        out.append(f"{files.get(s.get('file'), s.get('file'))} p.{pages}" if multi else f"p.{pages}")
    return "; ".join(out)


def render(tree: dict, changes: list | None) -> str:
    lang = "zh" if str(tree.get("language", "zh")).startswith("zh") else "en"
    L = LABELS[lang]
    files = {f["id"]: f["name"] for f in tree.get("source_files", [])}
    multi = len(files) > 1
    points = _points(tree)
    key = lambda p: (RANK[p["importance"]], DIFF.get(p.get("difficulty")), p["title"])  # noqa: E731
    groups = [
        (L["explicit"], sorted([p for p in points if not p.get("supplement") and p.get("exam_signal") == "explicit"], key=key)),
        (L["inferred"], sorted([p for p in points if not p.get("supplement") and p.get("exam_signal") != "explicit"], key=key)),
        (L["supp"], sorted([p for p in points if p.get("supplement")], key=key)),
    ]
    out = [f"# {L['title']} · {tree['course']}", "", L["disclaimer"], "", L["order"], ""]
    n = 0
    for heading, items in groups:
        if not items:
            continue
        out += [f"## {heading}", "", "| " + " | ".join(L["cols"]) + " |", "|" + "---|" * len(L["cols"])]
        for p in items:
            n += 1
            q = "、".join(L["q"][x] for x in p.get("question_types") or []) if lang == "zh" else \
                ", ".join(L["q"][x] for x in p.get("question_types") or [])
            src = L["supp_cell"] if p.get("supplement") else _cite(p, multi, files)
            cells = [str(n), p["title"], L["imp"][p["importance"]], L["diff"][p.get("difficulty")],
                     q or "—", src, p.get("importance_basis", "")]
            out.append("| " + " | ".join(c.replace("|", "\\|").replace("\n", " ") for c in cells) + " |")
        out.append("")
    if changes is not None:
        out += [f"## {L['changes']}", ""]
        if not changes:
            out.append(L["nochange"])
        for title, (kind, old, ref) in changes:
            note = L[kind].format(old=L["imp"].get(old, ""), hits=ref)
            out.append(f"- **{title}**：{note}" if lang == "zh" else f"- **{title}**: {note}")
        out.append("")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("tree", type=Path)
    parser.add_argument("--extraction", type=Path, help="extracted.json of the course material")
    parser.add_argument("--past-papers", type=Path, help="extracted.json of past papers")
    parser.add_argument("--out", type=Path, default=Path("ezstudy-out/priority-list.md"))
    parser.add_argument("--tree-out", type=Path,
                        help="save the re-ranked tree here, for study_plan.py and later steps")
    args = parser.parse_args(argv)

    tree = json.loads(args.tree.read_text(encoding="utf-8"))
    extraction = json.loads(args.extraction.read_text(encoding="utf-8")) if args.extraction else None
    errors, warnings = validate(tree, extraction)
    for w in warnings:
        print(f"WARNING: {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        print(f"{len(errors)} error(s): fix the tree and run again.")
        return 1
    changes = None
    if args.past_papers:
        past = json.loads(args.past_papers.read_text(encoding="utf-8"))
        lang = "zh" if str(tree.get("language", "zh")).startswith("zh") else "en"
        changes = apply_past_papers(tree, past, lang)
    text = render(tree, changes)
    if args.tree_out:
        args.tree_out.parent.mkdir(parents=True, exist_ok=True)
        args.tree_out.write_text(json.dumps(tree, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    print(text)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
