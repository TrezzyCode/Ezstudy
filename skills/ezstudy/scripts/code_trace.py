#!/usr/bin/env python3
"""Run a short Python program and record a line-by-line trace table with the call stack.

Each row is one executed line: which function (and call depth) ran it, the variables
that changed, the return value and anything printed. The trace comes from actually
running the code in a separate process with a time limit, so it matches real behaviour.

  code_trace.py snippet.py [--call "fact(3)"] [--vars n,result] [--out trace.html] [--md trace.md]
  code_trace.py --rows rows.json --out trace.html     # a hand-written trace (C, Java, ...), validated

Only trace code the user gave you for study. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from _common import md_cell, read_json, render_template, write_outputs

MAX_ROWS = 300
TIMEOUT_S = 10
REPR_LIMIT = 60
FILENAME = "<ezstudy-trace>"

L = {
    "zh": {"step": "#", "line": "行", "code": "代码", "func": "函数", "changes": "变量变化", "out": "输出",
           "ret": "返回", "calls": "调用", "cont": "（续）", "global": "全局", "trunc": "只记录了前 {n} 行执行，后面省略。用更小的输入再试。",
           "exc": "抛出异常：{e}", "timeout": "运行超过 {s} 秒，已停止（可能是死循环）。"},
    "en": {"step": "#", "line": "Line", "code": "Code", "func": "Function", "changes": "Changes", "out": "Output",
           "ret": "returns", "calls": "calls", "cont": " (cont.)", "global": "global", "trunc": "Only the first {n} executed lines are shown. Try a smaller input.",
           "exc": "Raised: {e}", "timeout": "Stopped after {s} s (maybe an endless loop)."},
}

# --------------------------------------------------------------- child process

CHILD = r'''
import io, json, sys, types
src, call, max_rows, limit, fname = json.loads(sys.stdin.read())
rows, pending, deferred, frames, out = [], {}, {}, {}, io.StringIO()

def short(v):
    try:
        r = repr(v)
    except Exception:
        r = "<?>"
    return r if len(r) <= limit else r[:limit - 1] + "…"

def visible(frame):
    keep = {}
    for k, v in frame.f_locals.items():
        if k.startswith("__") or isinstance(v, (types.FunctionType, types.ModuleType, type, types.BuiltinFunctionType)):
            continue
        keep[k] = short(v)
    return keep

def stack_of(frame):
    st = []
    f = frame
    while f is not None and f.f_code.co_filename == fname:
        st.append(id(f))
        f = f.f_back
    return list(reversed(st))

class Stop(Exception):
    pass

def finish(frame, ret=None, returning=False):
    row = pending.pop(id(frame), None)
    if row is None:
        return
    now = visible(frame)
    before = row.pop("_before")
    row["changes"] = {k: v for k, v in now.items() if before.get(k) != v}
    if returning:
        row["ret"] = short(ret)
    printed = out.getvalue()
    if printed:
        row["out"] = printed
        out.seek(0); out.truncate()

def open_row(frame, row):
    if len(rows) >= max_rows:
        raise Stop()
    rows.append(row)
    pending[id(frame)] = row

def resume(frame):
    """The frame is running again after a call: its line continues in a new row."""
    row = deferred.pop(id(frame), None)
    if row is not None:
        row["_before"] = row.pop("_snap")
        open_row(frame, row)

def tracer(frame, event, arg):
    if frame.f_code.co_filename != fname:
        return None
    fid = id(frame)
    if event == "call":
        name = frame.f_code.co_name
        args = ", ".join(f"{k}={short(frame.f_locals[k])}" for k in frame.f_code.co_varnames[:frame.f_code.co_argcount])
        frames[fid] = name if name == "<module>" else f"{name}({args})"
        parent = frame.f_back
        if parent is not None and id(parent) in pending:
            row = pending[id(parent)]
            row["calls"] = frames[fid]
            finish(parent)
            deferred[id(parent)] = {"line": row["line"], "func": row["func"], "depth": row["depth"],
                                    "stack": row["stack"], "resume": True, "_snap": visible(parent)}
    elif event == "line":
        resume(frame)
        finish(frame)
        st = stack_of(frame)
        open_row(frame, {"line": frame.f_lineno, "func": frames.get(fid, frame.f_code.co_name), "depth": len(st) - 1,
                         "stack": [frames.get(x, "?") for x in st], "_before": visible(frame)})
    elif event == "return":
        resume(frame)
        finish(frame, arg, returning=frame.f_code.co_name != "<module>")
    return tracer

result = {"truncated": False, "error": None}
code = compile(src + ("\n" + call if call else ""), fname, "exec")
g = {"__name__": "__main__"}
real_out = sys.stdout
sys.stdout = out
sys.settrace(tracer)
try:
    exec(code, g)
except Stop:
    result["truncated"] = True
except BaseException as e:
    result["error"] = f"{type(e).__name__}: {e}"
finally:
    sys.settrace(None)
    sys.stdout = real_out
for r in rows:
    r.pop("_before", None)
    r.setdefault("changes", {})
result["rows"] = rows
if out.getvalue() and rows:
    rows[-1]["out"] = rows[-1].get("out", "") + out.getvalue()
print(json.dumps(result, ensure_ascii=False))
'''


def run_trace(src: str, call: str | None) -> dict:
    try:
        proc = subprocess.run([sys.executable, "-I", "-c", CHILD],
                              input=json.dumps([src, call, MAX_ROWS, REPR_LIMIT, FILENAME]),
                              capture_output=True, text=True, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return {"rows": [], "truncated": False, "error": None, "timeout": True}
    if proc.returncode != 0 or not proc.stdout.strip():
        raise SystemExit(f"ERROR: could not trace the code:\n{proc.stderr.strip()[-800:]}")
    return json.loads(proc.stdout.strip().splitlines()[-1])


# --------------------------------------------------------------- hand-written rows

def validate_rows(data: dict) -> list[str]:
    errs = []
    rows = data.get("rows")
    if not isinstance(data.get("code"), str) or not data["code"].strip():
        errs.append("'code' (the source text) is required")
    if not isinstance(rows, list) or not rows:
        return errs + ["'rows' must be a non-empty list"]
    n_lines = len(str(data.get("code", "")).splitlines())
    for k, r in enumerate(rows, 1):
        if not isinstance(r, dict):
            errs.append(f"row {k}: must be an object")
            continue
        line = r.get("line")
        if not isinstance(line, int) or not 1 <= line <= max(n_lines, 1):
            errs.append(f"row {k}: line {line!r} is not a line of the code")
        if "changes" in r and not isinstance(r["changes"], dict):
            errs.append(f"row {k}: changes must be an object like {{\"i\": \"2\"}}")
        r.setdefault("changes", {})
        r.setdefault("func", "main")
        r.setdefault("stack", [r["func"]])
        r.setdefault("depth", len(r["stack"]) - 1)
    return errs


# --------------------------------------------------------------- output

def build_page(src: str, trace: dict, lang: str, title: str, only: list[str] | None, language: str) -> dict:
    t = L[lang]
    rows = trace["rows"]
    for r in rows:
        if only:
            r["changes"] = {k: v for k, v in r["changes"].items() if k in only}
        r["func"] = t["global"] if r["func"] == "<module>" else r["func"]
        r["stack"] = [t["global"] if s == "<module>" else s for s in r["stack"]]
        if r.get("calls", "").startswith("<"):      # comprehension or generator frames
            r.pop("calls")
    notes = []
    if trace.get("truncated"):
        notes.append(t["trunc"].format(n=MAX_ROWS))
    if trace.get("timeout"):
        notes.append(t["timeout"].format(s=TIMEOUT_S))
    if trace.get("error"):
        notes.append(t["exc"].format(e=trace["error"]))
    return {"lang": lang, "title": title, "code": src, "language": language, "rows": rows, "notes": notes}


def to_markdown(page: dict) -> str:
    t = L[page["lang"]]
    code_lines = page["code"].splitlines()
    out = [f"### {page['title']}", ""]
    out += [f"> {n}" for n in page["notes"]] + ([""] if page["notes"] else [])
    out += [f"| {t['step']} | {t['line']} | {t['code']} | {t['func']} | {t['changes']} | {t['out']} |",
            "|---|---|---|---|---|---|"]
    for k, r in enumerate(page["rows"], 1):
        line = r["line"]
        code = code_lines[line - 1].strip() if 0 < line <= len(code_lines) else ""
        changes = ", ".join(f"{a}={b}" for a, b in r["changes"].items())
        if "calls" in r:
            changes = (changes + "; " if changes else "") + f"{t['calls']} {r['calls']}"
        if "ret" in r:
            changes = (changes + "; " if changes else "") + f"{t['ret']} {r['ret']}"
        if r.get("resume"):
            code += t["cont"]
        func = "\u00a0\u00a0" * r.get("depth", 0) + r["func"]
        out.append(f"| {k} | {line} | `{md_cell(code)}` | {md_cell(func)} | {md_cell(changes) or '—'} | "
                   f"{md_cell(r.get('out', '').rstrip()) or ''} |")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", nargs="?", type=Path, help="a .py file to run and trace")
    parser.add_argument("--call", help='an expression to run after the file, e.g. "fact(3)"')
    parser.add_argument("--vars", help="only show these variables (comma-separated)")
    parser.add_argument("--rows", type=Path, help="hand-written trace JSON instead of running Python")
    parser.add_argument("--title")
    parser.add_argument("--lang", choices=["zh", "en"], default="zh")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--md", type=Path)
    args = parser.parse_args(argv)

    only = [v.strip() for v in args.vars.split(",")] if args.vars else None
    if args.rows:
        data = read_json(args.rows)
        errs = validate_rows(data)
        if errs:
            for e in errs:
                print(f"ERROR: {e}")
            print(f"{len(errs)} error(s): nothing was drawn.")
            return 1
        src, trace, language = data["code"], {"rows": data["rows"]}, data.get("language", "")
        title = args.title or data.get("title", "Trace")
    elif args.source:
        try:
            src = args.source.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"ERROR: cannot read {args.source}: {exc}")
            return 1
        try:
            compile(src, str(args.source), "exec")
        except SyntaxError as exc:
            print(f"ERROR: {args.source} is not valid Python ({exc}). For other languages write rows by hand: --rows.")
            return 1
        src = src.rstrip("\n")
        trace, language = run_trace(src, args.call), "python"
        if args.call:
            src += "\n" + args.call
        title = args.title or (f"{args.call}" if args.call else args.source.name)
    else:
        parser.error("give a .py file or --rows")
    page = build_page(src.rstrip("\n"), trace, args.lang, title, only, language)
    html = render_template("code-trace.html", page) if args.out else None
    write_outputs(html, to_markdown(page), args.out, args.md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
