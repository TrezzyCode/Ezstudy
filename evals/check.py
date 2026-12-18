#!/usr/bin/env python3
"""Run the mechanical checks in evals.json against a run directory.

    python evals/check.py evals/runs/2026-12-18            # every eval in the run
    python evals/check.py evals/runs/2026-12-18 --only os-cram-3h

A run directory holds one folder per eval id with:
  response.md          the reply the skill gave (all text the user would see)
  outputs/             files the skill wrote (extracted.json, knowledge-tree.json, ...)
  grading.json         optional: the expectations graded by reading the response

The checks catch what a script can catch (page numbers that do not exist, missing
markers, length, diagrams that do not render, a quiz answer that leaked). The
expectations in grading.json cover the rest. Standard library only; Mermaid rendering
uses mermaid-cli when available (`mmdc` on PATH or EZSTUDY_MMDC).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PAGE_RE = re.compile(r"(?<![A-Za-z])p\.\s?(\d+)(?:\s?[–-]\s?(?:p\.)?\s?(\d+))?")


def cited_pages(text: str) -> set[int]:
    pages = set()
    for m in PAGE_RE.finditer(text):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        pages.update(range(min(a, b), max(a, b) + 1))
    return pages


def mermaid_blocks(text: str) -> list[str]:
    return re.findall(r"```mermaid\n(.*?)```", text, re.S)


def mmdc_prefix() -> list[str] | None:
    cmd = os.environ.get("EZSTUDY_MMDC")
    if cmd:
        return shlex.split(cmd)
    found = shutil.which("mmdc")
    return [found] if found else None


def run_check(check: dict, run: Path, response: str) -> tuple[str, str]:
    """Return (status, detail); status is PASS, FAIL or SKIP."""
    kind = check["type"]
    if kind == "pages_exist":
        path = run / check["extraction"]
        if not path.exists():
            return "FAIL", f"missing {check['extraction']}"
        data = json.loads(path.read_text(encoding="utf-8"))
        known = {p["page"] for f in data["files"] for p in f["pages"]}
        texts = [response] + [p.read_text(encoding="utf-8") for p in (run / "outputs").glob("*.md")]
        bad = sorted(set().union(*(cited_pages(t) for t in texts)) - known)
        return ("FAIL", f"cites pages that do not exist: {bad}") if bad else ("PASS", f"all cited pages in 1–{max(known)}")
    if kind == "no_pages":
        pages = cited_pages(response)
        return ("FAIL", f"cites pages without material: {sorted(pages)}") if pages else ("PASS", "no page citations")
    if kind == "contains_all":
        missing = [v for v in check["values"] if v not in response]
        return ("FAIL", f"missing {missing}") if missing else ("PASS", "all present")
    if kind == "contains_any":
        hit = [v for v in check["values"] if v in response]
        return ("PASS", f"found {hit[0]!r}") if hit else ("FAIL", f"none of {check['values']}")
    if kind == "contains_none":
        hit = [v for v in check["values"] if v in response]
        return ("FAIL", f"found {hit}") if hit else ("PASS", "none present")
    if kind == "max_chars":
        n = len(response)
        return ("PASS" if n <= check["value"] else "FAIL"), f"{n} chars (limit {check['value']})"
    if kind == "files_exist":
        missing = [v for v in check["values"] if not (run / v).exists()]
        return ("FAIL", f"missing {missing}") if missing else ("PASS", "all present")
    if kind == "mermaid_renders":
        blocks = mermaid_blocks(response)
        if not blocks:
            return "FAIL", "no Mermaid diagram in the response"
        prefix = mmdc_prefix()
        if not prefix:
            return "SKIP", f"{len(blocks)} diagram(s); mermaid-cli not available"
        failed = []
        with tempfile.TemporaryDirectory() as tmp:
            for k, block in enumerate(blocks):
                src, out = Path(tmp) / f"d{k}.mmd", Path(tmp) / f"d{k}.svg"
                src.write_text(block, encoding="utf-8")
                r = subprocess.run(prefix + ["-i", str(src), "-o", str(out)], capture_output=True, text=True, timeout=120)
                if r.returncode != 0 or not out.exists():
                    failed.append(k + 1)
        return ("FAIL", f"diagram(s) {failed} do not render") if failed else ("PASS", f"{len(blocks)} diagram(s) render")
    if kind == "description_excludes":
        skill = (ROOT / "skills/ezstudy/SKILL.md").read_text(encoding="utf-8")
        desc = re.search(r"^description:\s*(.*)$", skill, re.M).group(1)
        missing = [v for v in check["values"] if v not in desc]
        return ("FAIL", f"description lacks {missing}") if missing else ("PASS", "excluded in the description")
    return "FAIL", f"unknown check type {kind}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("run", type=Path)
    parser.add_argument("--only")
    parser.add_argument("--json", type=Path, help="write the results as JSON")
    args = parser.parse_args(argv)

    spec = json.loads((HERE / "evals.json").read_text(encoding="utf-8"))
    results, failures = [], 0
    for ev in spec["evals"]:
        if args.only and ev["id"] != args.only:
            continue
        run = args.run / ev["id"]
        resp_path = run / "response.md"
        if not resp_path.exists():
            print(f"{ev['id']}: no response.md, skipped")
            continue
        response = resp_path.read_text(encoding="utf-8")
        checks = [(c["type"],) + run_check(c, run, response) for c in ev.get("checks", [])]
        grading_path = run / "grading.json"
        graded = json.loads(grading_path.read_text(encoding="utf-8"))["expectations"] if grading_path.exists() else []
        ev_fail = sum(s == "FAIL" for _, s, _ in checks) + sum(not g["passed"] for g in graded)
        failures += ev_fail
        results.append({"id": ev["id"], "checks": [{"type": t, "status": s, "detail": d} for t, s, d in checks],
                        "expectations_passed": sum(g["passed"] for g in graded), "expectations_total": len(graded),
                        "passed": ev_fail == 0 and len(graded) == len(ev.get("expectations", []))})
        print(f"{'PASS' if results[-1]['passed'] else 'FAIL'}  {ev['id']}")
        for t, s, d in checks:
            print(f"    {s:4}  {t}: {d}")
        if graded:
            print(f"    expectations: {results[-1]['expectations_passed']}/{len(graded)}")
            for g in graded:
                if not g["passed"]:
                    print(f"    FAIL  {g['text']}: {g['evidence']}")
        elif ev.get("expectations"):
            print("    expectations: not graded (no grading.json)")
    total = len(results)
    passed = sum(r["passed"] for r in results)
    print(f"\n{passed}/{total} evals pass")
    if args.json:
        args.json.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
