#!/usr/bin/env python3
"""Question dashboard: multiple-choice questions and flashcards from the slides or past papers,
as a self-contained practice page and as Markdown for chat.

  quiz.py questions.json [--out quiz.html] [--md quiz.md] [--anki cards.csv]

The page shows one question at a time, asks how sure the student is, gives feedback right
after each answer (why the right option is right, why each wrong one is wrong, the page),
then repeats every miss and unsure answer until all are right. Optional flashcards ("cards":
front, back, source) get their own mode: recall, show the back, rate it; the ones not known
come back until known. Progress stays in the
browser on this computer; the page makes no network requests. Input format:
references/question-dashboard.md. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from pathlib import Path

from _common import read_json, render_template, write_outputs

LETTERS = "ABCDE"
TYPES = ("concept", "why", "compare", "apply", "calculation", "trace")
CATCH_ALL = re.compile(r"(以上(都|皆|全部)?(对|正确|错|不对|都不是)|都不(对|正确)|all of the above|none of the above)", re.I)

T = {
    "zh": {"supp": "补充·待核实", "answer": "答案", "why": "为什么", "wrong": "错误选项", "src": "来源",
           "past": "仿", "md_hint": "先自己选，再展开答案。", "cards": "闪卡", "back": "背面"},
    "en": {"supp": "Supplement · verify", "answer": "Answer", "why": "Why", "wrong": "Wrong options", "src": "Source",
           "past": "Like", "md_hint": "Choose first, then open the answer.", "cards": "Flashcards", "back": "Back"},
}


def cite(q: dict, lang: str) -> str:
    if q.get("supplement"):
        return T[lang]["supp"]
    return str(q.get("source") or "")


def validate(data: dict) -> tuple[list[str], list[str]]:
    """(errors, warnings). Errors stop the page; warnings are worth fixing."""
    errs, warns = [], []
    qs = data.get("questions", [])
    cards = data.get("cards", [])
    if not isinstance(qs, list) or not isinstance(cards, list) or not (qs or cards):
        return ["'questions' (and/or 'cards') must be a non-empty list"], warns
    for key in ("lang", "ui"):
        if data.get(key, "zh") not in T:
            errs.append(f"'{key}' must be 'zh' or 'en'")
    for k, c in enumerate(cards, 1):
        cid = c.get("id") or f"#{k}"
        if not str(c.get("front", "")).strip() or not str(c.get("back", "")).strip():
            errs.append(f"card {cid}: needs 'front' and 'back'")
        if not (c.get("source") or c.get("supplement")):
            errs.append(f"card {cid}: needs 'source' (p.N) or 'supplement': true")
    seen, positions = set(), []
    for k, q in enumerate(qs, 1):
        qid = q.get("id") or f"#{k}"
        if qid in seen:
            errs.append(f"question {qid}: duplicate id")
        seen.add(qid)
        if not str(q.get("stem", "")).strip():
            errs.append(f"question {qid}: needs 'stem'")
        opts = q.get("options")
        if not isinstance(opts, list) or not 3 <= len(opts) <= 5 or not all(str(o).strip() for o in opts):
            errs.append(f"question {qid}: 'options' must list 3 to 5 non-empty choices (A–D is the norm)")
            continue
        if len({str(o).strip().lower() for o in opts}) != len(opts):
            errs.append(f"question {qid}: two options are the same")
        ans = q.get("answer")
        if not isinstance(ans, int) or not 0 <= ans < len(opts):
            errs.append(f"question {qid}: 'answer' must be the index of the right option (0 = A)")
        else:
            positions.append(ans)
        if not str(q.get("explain", "")).strip():
            errs.append(f"question {qid}: needs 'explain' (why the right option is right)")
        if not (q.get("source") or q.get("supplement")):
            errs.append(f"question {qid}: needs 'source' (p.N, or a past-paper question) or 'supplement': true")
        wrong = q.get("why_wrong")
        if wrong is not None and (not isinstance(wrong, list) or len(wrong) != len(opts)):
            errs.append(f"question {qid}: 'why_wrong' must have one entry per option (null for the right one)")
        elif not wrong:
            warns.append(f"question {qid}: no 'why_wrong'; saying why each wrong option is wrong teaches the most")
        if any(CATCH_ALL.search(str(o)) for o in opts):
            warns.append(f"question {qid}: avoid 'all / none of the above'; use a plausible wrong answer instead")
        if q.get("type") and q["type"] not in TYPES:
            warns.append(f"question {qid}: unknown type '{q['type']}' (use one of {', '.join(TYPES)})")
    if len(positions) >= 4 and max(positions.count(i) for i in set(positions)) > len(positions) / 2:
        warns.append("more than half the right answers sit in the same position; vary it "
                     "(the page shuffles options, but chat and print show them as written)")
    return errs, warns


def quiz_md(data: dict) -> str:
    lang = data.get("lang", "zh")
    t = T[lang]
    out = [f"# {data.get('title', 'Quiz')}", "", t["md_hint"], ""]
    for n, q in enumerate(data.get("questions", []), 1):
        src = cite(q, lang)
        past = f" · {t['past']} {q['past_paper']}" if q.get("past_paper") else ""
        out += [f"**{n}. {q['stem']}**" + (f" · {src}" if src else "") + past, ""]
        out += [f"- {LETTERS[i]}. {o}" for i, o in enumerate(q["options"])]
        out += ["", f"<details><summary>{t['answer']}</summary>", "",
                f"{LETTERS[q['answer']]}. {q['explain']}" + (f" ({src})" if src else "")]
        colon, sep = ("：", "；") if lang == "zh" else (": ", "; ")
        wrong = [f"{LETTERS[i]}{colon}{w}" for i, w in enumerate(q.get("why_wrong") or []) if w and i != q["answer"]]
        if wrong:
            out += ["", f"{t['wrong']}{colon}" + sep.join(w.rstrip("。；;") for w in wrong) + ("。" if lang == "zh" else "")]
        out += ["", "</details>", ""]
    if data.get("cards"):
        out += [f"## {t['cards']}", ""]
        for n, c in enumerate(data["cards"], 1):
            src = cite(c, lang)
            out += [f"**{n}. {c['front']}**" + (f" · {src}" if src else ""), "",
                    f"<details><summary>{t['back']}</summary>", "", str(c["back"]), "", "</details>", ""]
    return "\n".join(out)


def anki_csv(data: dict) -> str:
    """Front: the question and its options. Back: the answer, the reason and the source."""
    lang = data.get("lang", "zh")
    buf = io.StringIO()
    w = csv.writer(buf)
    for c in data.get("cards", []):
        src = cite(c, lang)
        w.writerow([c["front"], str(c["back"]).replace("\n", "<br>") + (f"<br>({src})" if src else ""), c.get("point", "")])
    for q in data.get("questions", []):
        front = q["stem"] + "<br>" + "<br>".join(f"{LETTERS[i]}. {o}" for i, o in enumerate(q["options"]))
        src = cite(q, lang)
        back = f"{LETTERS[q['answer']]}. {q['options'][q['answer']]}<br>{q['explain']}" + (f"<br>({src})" if src else "")
        w.writerow([front, back, q.get("point", "")])
    return buf.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("questions", type=Path)
    parser.add_argument("--out", type=Path, help="write the practice page (HTML)")
    parser.add_argument("--md", type=Path, help="also save the Markdown version")
    parser.add_argument("--anki", type=Path, help="also write an Anki-importable CSV (front, back, point)")
    args = parser.parse_args(argv)
    data = read_json(args.questions)
    errs, warns = validate(data)
    for w in warns:
        print(f"WARNING: {w}")
    if errs:
        for e in errs:
            print(f"ERROR: {e}")
        return 1
    data.setdefault("lang", "zh")
    data.setdefault("ui", data["lang"])
    data.setdefault("questions", [])
    data.setdefault("cards", [])
    html = render_template("quiz.html", data) if args.out else None
    if args.anki:
        args.anki.parent.mkdir(parents=True, exist_ok=True)
        args.anki.write_text(anki_csv(data), encoding="utf-8")
        print(f"wrote {args.anki}")
    write_outputs(html, quiz_md(data), args.out, args.md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
