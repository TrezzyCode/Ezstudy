#!/usr/bin/env python3
"""Turn a knowledge tree into a study plan for one route.

    python scripts/study_plan.py cram  TREE.json --hours 6 [--start "2026-12-18 19:00"] [--per-day 8]
    python scripts/study_plan.py quick TREE.json [--targets p8,p9]
    python scripts/study_plan.py long  TREE.json --weeks 4 --per-day 2 [--start 2026-12-21]
    add --out PLAN.md to save the Markdown as well as printing it

cram   hour-by-hour time blocks in cram order, with a mock test and a final review
quick  a "do this, then this" path: the targets plus everything they depend on
long   weekly stages in dependency order with spaced reviews before the exam

Output is Markdown with a Mermaid gantt chart. The plan only orders and
times the points; the model writes the content of each block.
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from knowledge_map import validate  # noqa: E402

RANK = {"high": 0, "medium": 1, "low": 2}
DIFF = {"easy": 0, "medium": 1, "hard": 2}

# Cram budget. Minutes per point scale with importance and difficulty; the
# shares below keep time for a mock test, a last review and slippage.
BASE_MINUTES = {"high": 25, "medium": 15, "low": 0}      # low points only if time is left
DIFF_FACTOR = {"easy": 1.0, "medium": 1.4, "hard": 1.8}
MIN_POINT_MINUTES = 10
MOCK_SHARE, REVIEW_SHARE, BUFFER_SHARE = 0.15, 0.10, 0.10
# 50 minutes on, 10 off: a practical rhythm for long evenings, not a research claim.
BLOCK_MINUTES, BREAK_MINUTES = 50, 10
# Each later day of a multi-day cram opens with a retest of yesterday's misses and unsure
# answers (successive relearning: retest across days until each is answered right).
RELEARN_MINUTES = 15

T = {
    "zh": {"cram": "临考时间块", "quick": "快速上手路径", "long": "长期学习计划", "block": "时间块", "skim": "先扫一眼前置：",
           "time": "时间", "content": "内容", "do": "做法", "break": "休息", "mock": "限时模拟测试",
           "review": "最后复盘", "buffer": "机动时间", "spare": "时间富余再看",
           "dropped": "这次放弃（低优先级或时间不够）", "learn": "学习并自测", "mixed": "交错回顾：混合前面各块的题",
           "step": "步骤", "why": "为什么在这一步", "need": "需要先学", "target": "目标",
           "week": "第 {n} 周", "stage": "阶段", "points": "知识点", "selftest": "本周自测",
           "reviews": "复习安排", "final": "考前总复习", "slack": "机动周（补漏、模拟卷）",
           "act_learn": "看一句话记法 → 遮住回忆 → 做 2–3 道题", "act_hard": "先看例题再独立做一遍，记下易错点",
           "act_mock": "按题型限时做题，对答案、评分点、错因", "act_review": "只看速记表和错题，不再学新内容",
           "act_quick": "看懂到能用为止，跑通一个最小例子",
           "second": "第二轮", "act_second": "打乱顺序自测全部高重要度知识点，错的回原页再看",
           "relearn": "复测", "act_relearn": "先测前一天的错题和“不确定”的题，答对才移出，答错的今天再测一次",
           "relearn_rule": "复测规则：自测时给每题打“会 / 不确定 / 不会”，后两种记进错题表；在不同日子里连续答对 3 次才算掌握。",
           "note": "> 这是按材料信号排出的计划，不保证押中考点；时间不够时先砍低优先级，不要每块都只做一半。"},
    "en": {"skim": "Skim the prerequisites first: ", "cram": "Cram time blocks", "quick": "Quick-start path", "long": "Long-term plan", "block": "Block",
           "time": "Time", "content": "Content", "do": "How", "break": "Break", "mock": "Timed mock test",
           "review": "Final review", "buffer": "Buffer", "spare": "If time is left",
           "dropped": "Skipped this time (low priority or no time)", "learn": "Learn and self-test", "mixed": "Interleaved recall: mixed questions from earlier blocks",
           "step": "Step", "why": "Why now", "need": "Needs first", "target": "Target",
           "week": "Week {n}", "stage": "Stage", "points": "Points", "selftest": "Self-test this week",
           "reviews": "Reviews", "final": "Final review before the exam", "slack": "Slack week (gaps, mock papers)",
           "act_learn": "Read the one-line hook → cover it and recall → 2–3 questions", "act_hard": "Study the worked example, redo it alone, note the trap",
           "act_mock": "Timed questions by type; check answers, marking points and causes", "act_review": "Cheat sheet and mistakes only; nothing new",
           "act_quick": "Learn it until you can use it; run one minimal example",
           "second": "Second pass", "act_second": "Shuffled self-test over every high point; reread the page for each miss",
           "relearn": "Retest", "act_relearn": "Retest yesterday's misses and unsure answers first; an item leaves the list only when answered right, a miss is retested again today",
           "relearn_rule": "Retest rule: mark every self-test answer Got it / Unsure / No idea and put the last two on the mistakes list; an item is learned after it is answered right on 3 different days.",
           "note": "> This plan follows signals in the material and does not predict the exam. When time runs short, drop low-priority points instead of doing every block halfway."},
}


QT = {
    "zh": {"concept": "概念简答", "trace": "代码跟踪", "calculation": "手算", "design": "设计", "comparison": "对比"},
    "en": {"concept": "short answer", "trace": "code tracing", "calculation": "hand calculation", "design": "design",
           "comparison": "compare"},
}


def points_of(tree: dict) -> list[dict]:
    return [p for c in tree["chapters"] for t in c["topics"] for p in t["points"]]


def cram_order(points: list[dict]) -> list[dict]:
    """High and easy first, then high and hard, then medium, then low."""
    return sorted(points, key=lambda p: (RANK[p["importance"]], DIFF.get(p.get("difficulty"), 1)))


def topo_order(points: list[dict], keep: set[str] | None = None, course_order: bool = False) -> list[dict]:
    """Dependency order (prerequisites first). Ties are broken by cram order, or by the
    order of the material when course_order is set (the long-term route follows the course)."""
    by_id = {p["id"]: p for p in points}
    keep = keep or set(by_id)
    indeg = {pid: 0 for pid in keep}
    for pid in keep:
        for d in by_id[pid].get("depends_on") or []:
            if d in keep:
                indeg[pid] += 1
    rank = {p["id"]: i for i, p in enumerate(points if course_order else cram_order(points))}
    ready = sorted([pid for pid, n in indeg.items() if n == 0], key=rank.get)
    out = []
    while ready:
        pid = ready.pop(0)
        out.append(by_id[pid])
        for q in keep:
            if pid in (by_id[q].get("depends_on") or []):
                indeg[q] -= 1
                if indeg[q] == 0:
                    ready.append(q)
        ready.sort(key=rank.get)
    return out


def _cite(p: dict, lang: str = "zh") -> str:
    if p.get("supplement"):
        return "补充·待核实" if lang == "zh" else "Supplement · verify"
    return "; ".join("p." + ",".join(map(str, s.get("pages") or [])) for s in p.get("sources") or [])


# Mermaid's default gantt colours are saturated purple and yellow; use the EzStudy palette.
THEME = ("%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#eef5fc', "
         "'primaryBorderColor': '#0b6bcb', 'primaryTextColor': '#1f1e1c', 'lineColor': '#a39e98', "
         "'taskBkgColor': '#eef5fc', 'taskBorderColor': '#0b6bcb', 'taskTextColor': '#0d2a4a', "
         "'taskTextOutsideColor': '#1f1e1c', 'sectionBkgColor': '#f6f5f4', 'altSectionBkgColor': '#ffffff', "
         "'sectionBkgColor2': '#f6f5f4', 'gridColor': '#e5e2de', 'todayLineColor': '#b54708'}}}%%")


def _gantt(title: str, rows: list[tuple[str, str, dt.datetime, int]], fmt: str = "YYYY-MM-DD HH:mm") -> str:
    """rows: (section, label, start, minutes)."""
    lines = ["```mermaid", THEME, "gantt", f"  title {title}", f"  dateFormat {fmt}",
             "  axisFormat %m-%d %H:%M" if "HH" in fmt else "  axisFormat %m-%d"]
    section = None
    for i, (sec, label, start, minutes) in enumerate(rows):
        if sec != section:
            lines.append(f"  section {sec}")
            section = sec
        # ':' '#' ';' break Mermaid gantt task names.
        cjk = any("\u4e00" <= ch <= "\u9fff" for ch in label)
        label = label.replace(":", "：" if cjk else " -").replace("#", "").replace(";", "，" if cjk else ",")
        stamp = start.strftime("%Y-%m-%d %H:%M" if "HH" in fmt else "%Y-%m-%d")
        dur = f"{minutes}m" if "HH" in fmt else f"{max(1, round(minutes / 1440))}d"
        lines.append(f"  {label} :t{i}, {stamp}, {dur}")
    lines.append("```")
    return "\n".join(lines)


# ---------------------------------------------------------------- cram

def plan_cram(tree: dict, hours: float, start: dt.datetime, per_day: float, lang: str) -> str:
    L = T[lang]
    total = int(hours * 60)
    # Breaks come out of the same hours, so the learning minutes shrink by 50/60.
    study = int(total * (1 - MOCK_SHARE - REVIEW_SHARE - BUFFER_SHARE)
                * BLOCK_MINUTES / (BLOCK_MINUTES + BREAK_MINUTES))
    days_planned = math.ceil(total / (per_day * 60)) if per_day else 1
    # The retest slots of days 2, 3, ... come out of the learning time, with the break each displaces.
    study -= round(RELEARN_MINUTES * (days_planned - 1) * (BLOCK_MINUTES + BREAK_MINUTES) / BLOCK_MINUTES)
    ordered = cram_order(points_of(tree))

    def need(p: dict) -> int:
        return round(BASE_MINUTES[p["importance"]] * DIFF_FACTOR.get(p.get("difficulty"), 1.4))

    highs = [p for p in ordered if p["importance"] == "high"]
    mediums = [p for p in ordered if p["importance"] == "medium"]
    lows = [p for p in ordered if p["importance"] == "low"]
    chosen: list[tuple[dict, int]] = []
    dropped: list[dict] = []
    # High points come first and are never dropped for medium ones: when they do
    # not fit at full length, every high point gets proportionally less time.
    high_total = sum(need(p) for p in highs)
    scale = min(1.0, study / high_total) if high_total else 1.0
    for p in highs:
        chosen.append((p, max(MIN_POINT_MINUTES, math.floor(need(p) * scale))))
    while chosen and sum(m for _, m in chosen) > study:
        dropped.insert(0, chosen.pop()[0])
    used = sum(m for _, m in chosen)
    for p in mediums:
        # A medium point never takes time that a dropped high point could not get.
        if not dropped and used + need(p) <= study:
            chosen.append((p, need(p)))
            used += need(p)
        else:
            dropped.append(p)
    spare = []
    for p in lows:
        if not dropped and study - used >= MIN_POINT_MINUTES:
            chosen.append((p, MIN_POINT_MINUTES))
            used += MIN_POINT_MINUTES
        else:
            spare.append(p)

    chosen_ids = {p["id"] for p, _ in chosen}
    by_id = {p["id"]: p for p in ordered}
    skimmed: set[str] = set()
    # Pack the points into blocks, ending every second block with interleaved recall.
    blocks: list[list[tuple[dict, int]]] = [[]]
    room = BLOCK_MINUTES
    for p, m in chosen:
        if m > room and blocks[-1]:
            blocks.append([])
            room = BLOCK_MINUTES
        blocks[-1].append((p, m))
        room -= m
    rows, table = [], []
    clock = start
    day_used, day_start = 0, start
    # Days the hours were meant to cover (6 h at 2 h/day = 3 days). A slot that
    # would push the plan past the last of them stays on the current day when
    # the buffer can absorb the overrun: the buffer exists for exactly this.
    slack = int(total * BUFFER_SHARE)
    max_days = math.ceil(total / (per_day * 60)) if per_day else 1
    day_index = 0

    def place(m: int) -> None:
        nonlocal clock, day_used, day_start, slack, day_index
        if not per_day:
            return
        over = int(day_used + m - per_day * 60)
        if over <= 0:
            return
        if day_index + 1 >= max_days and over <= slack:
            slack -= over
            return
        day_index += 1
        day_start = day_start + dt.timedelta(days=1)
        clock, day_used = day_start, 0
        # A new day starts with the retest of yesterday's mistakes.
        table.append((L["relearn"], clock, RELEARN_MINUTES, "", L["act_relearn"], ""))
        rows.append((L["relearn"], f"{L['relearn']} {day_index + 1}", clock, RELEARN_MINUTES))
        clock += dt.timedelta(minutes=RELEARN_MINUTES)
        day_used += RELEARN_MINUTES

    for i, block in enumerate(blocks, start=1):
        minutes = sum(m for _, m in block)
        place(minutes)
        names = "、".join(p["title"] for p, _ in block) if lang == "zh" else ", ".join(p["title"] for p, _ in block)
        hard = any(p.get("difficulty") == "hard" or p["type"] in ("algorithm", "example", "code") for p, _ in block)
        how = L["act_hard"] if hard else L["act_learn"]
        if i % 2 == 0:
            how += "；" + L["mixed"] if lang == "zh" else "; " + L["mixed"]
        # Prerequisites that are not in the plan: name them so the gap is visible.
        missing = []
        for p, _ in block:
            for d in p.get("depends_on") or []:
                if d not in chosen_ids and d in by_id and by_id[d] not in missing:
                    missing.append(by_id[d])
        skimmed.update(d["id"] for d in missing)
        if missing:
            sep = "、" if lang == "zh" else ", "
            how += ("；" if lang == "zh" else "; ") + L["skim"] + sep.join(f"{d['title']} {_cite(d, lang)}" for d in missing)
        cites = ("；" if lang == "zh" else "; ").join(f"{p['title']} {_cite(p, lang)}" for p, _ in block)
        table.append((f"{L['block']} {i}", clock, minutes, names, how, cites))
        rows.append((L["learn"], f"{L['block']} {i}", clock, minutes))
        clock += dt.timedelta(minutes=minutes + BREAK_MINUTES)
        day_used += minutes + BREAK_MINUTES
    # Time left after every point: a second, interleaved pass over the high points.
    spare_minutes = study - used
    if spare_minutes >= 20:
        place(spare_minutes)
        table.append((L["second"], clock, spare_minutes, "", L["act_second"], ""))
        rows.append((L["learn"], L["second"], clock, spare_minutes))
        clock += dt.timedelta(minutes=spare_minutes + BREAK_MINUTES)
        day_used += spare_minutes + BREAK_MINUTES
    for label, share, how in ((L["mock"], MOCK_SHARE, L["act_mock"]), (L["review"], REVIEW_SHARE, L["act_review"])):
        m = int(total * share)
        # The mock test and the final review respect the daily limit too.
        place(m)
        table.append((label, clock, m, "", how, ""))
        rows.append((label, label, clock, m))
        clock += dt.timedelta(minutes=m)
        day_used += m

    out = [f"# {L['cram']} · {tree['course']}", "", L["note"], "",
           f"| {L['block']} | {L['time']} | {L['content']} | {L['do']} |", "|---|---|---|---|"]
    for name, when, m, names, how, cites in table:
        span = f"{when:%m-%d %H:%M}–{(when + dt.timedelta(minutes=m)):%H:%M}"
        content = cites or names
        out.append(f"| {name} | {span} | {content or '—'} | {how} |")
    buffer_min = slack
    out += ["", f"{L['buffer']}: {buffer_min} min", "", L["relearn_rule"], ""]
    colon, sep = ("：", "、") if lang == "zh" else (": ", ", ")
    if spare:
        out.append(f"**{L['spare']}**{colon}" + sep.join(p["title"] for p in spare))
    not_skimmed = [p for p in dropped if p["id"] not in skimmed]
    if not_skimmed:
        out.append(f"**{L['dropped']}**{colon}" + sep.join(p["title"] for p in not_skimmed))
    out += ["", _gantt(L["cram"], rows)]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- quick

def plan_quick(tree: dict, targets: list[str], lang: str) -> str:
    L = T[lang]
    pts = points_of(tree)
    by_id = {p["id"]: p for p in pts}
    unknown = [t for t in targets if t not in by_id]
    if unknown:
        raise SystemExit(f"unknown target ids: {unknown}")
    if not targets:
        targets = [p["id"] for p in pts if p["importance"] == "high"]
    keep: set[str] = set()
    stack = list(targets)
    while stack:
        pid = stack.pop()
        if pid in keep:
            continue
        keep.add(pid)
        stack.extend(by_id[pid].get("depends_on") or [])
    path = topo_order(pts, keep)
    out = [f"# {L['quick']} · {tree['course']}", "",
           f"| {L['step']} | {L['content']} | {L['need']} | {L['do']} |", "|---|---|---|---|"]
    for i, p in enumerate(path, start=1):
        deps = ("、" if lang == "zh" else ", ").join(by_id[d]["title"] for d in p.get("depends_on") or [] if d in keep) or "—"
        tag = f"（{L['target']}）" if lang == "zh" else f" ({L['target'].lower()})"
        mark = f"**{p['title']}**{tag}" if p["id"] in targets else p["title"]
        out.append(f"| {i} | {mark} {_cite(p, lang)} | {deps} | {L['act_quick']} |")
    out += ["", "```mermaid", THEME, "flowchart LR"]
    for i, p in enumerate(path, start=1):
        label = f"{i}. {p['title']}".replace('"', "#quot;")
        out.append(f'  s{i}["{label}"]')
    step = {p["id"]: i for i, p in enumerate(path, start=1)}
    for p in path:
        for d in p.get("depends_on") or []:
            if d in step:
                out.append(f"  s{step[d]} --> s{step[p['id']]}")
    out.append("```")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- long

MAX_REVIEWS = 4


def review_offsets(days_left: int) -> list[int]:
    """Days after a stage ends for each review of it.

    Gaps expand (1, 3, 7, 14 days) and none is longer than about 20% of the
    time left to the exam: Cepeda et al. (2008) found the best gap falls from
    about 20-40% of the retention interval at one week to 5-10% at one year.
    Expanding and equal gaps work about as well (Latimier et al., 2021); what
    matters is that each review is a retest. At most MAX_REVIEWS reviews, all
    before the final review day.
    """
    offsets, day = [], 0
    for gap in (1, 3, 7, 14, 28):
        gap = min(gap, max(1, round(days_left * 0.2)))
        day += gap
        if day >= days_left - 1 or len(offsets) == MAX_REVIEWS:
            break
        offsets.append(day)
    return offsets


def plan_long(tree: dict, weeks: int, per_day: float, start: dt.date, lang: str) -> str:
    L = T[lang]
    pts = topo_order(points_of(tree), course_order=True)
    study_weeks = max(1, weeks - 1)  # keep the last week for slack and mock papers
    per_week = math.ceil(len(pts) / study_weeks)
    stages = [pts[i:i + per_week] for i in range(0, len(pts), per_week)]
    exam = start + dt.timedelta(days=7 * weeks)
    stage_rows: list = []
    review_rows: list = []
    out = [f"# {L['long']} · {tree['course']}", "",
                     f"{weeks} × 7 d · {per_day:g} h/d", "",
                     f"| {L['stage']} | {L['points']} | {L['selftest']} | {L['reviews']} |", "|---|---|---|---|"]
    for n, stage in enumerate(stages, start=1):
        first = start + dt.timedelta(days=7 * (n - 1))
        days_left = (exam - first).days
        reviews = [first + dt.timedelta(days=6 + o) for o in review_offsets(days_left - 6)]
        names = "、".join(p["title"] for p in stage) if lang == "zh" else ", ".join(p["title"] for p in stage)
        qnames = QT[lang]
        test = ("、" if lang == "zh" else ", ").join(qnames[q] for q in sorted({q for p in stage for q in p.get("question_types") or []})) or "—"
        out.append(f"| {L['week'].format(n=n)} | {names} | {test} | {', '.join(f'{d:%m-%d}' for d in reviews) or '—'} |")
        stage_rows.append((L["stage"], L["week"].format(n=n), dt.datetime.combine(first, dt.time()), 7 * 1440))
        for r in reviews:
            review_rows.append((L["reviews"], f"{L['week'].format(n=n)} ↺", dt.datetime.combine(r, dt.time()), 1440))
    slack_start = start + dt.timedelta(days=7 * len(stages))
    if slack_start < exam:
        stage_rows.append((L["stage"], L["slack"], dt.datetime.combine(slack_start, dt.time()),
                           (exam - slack_start).days * 1440))
    rows = stage_rows + review_rows
    out += ["", L["relearn_rule"], "", f"**{L['final']}**: {exam - dt.timedelta(days=1):%m-%d}", "",
            _gantt(L["long"], rows, fmt="YYYY-MM-DD")]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="route", required=True)
    cram = sub.add_parser("cram")
    cram.add_argument("--hours", type=float, required=True, help="study hours available before the exam")
    cram.add_argument("--start", help='"YYYY-MM-DD HH:MM", default: the next full hour')
    cram.add_argument("--per-day", type=float, default=0, help="max study hours per day (0 = no limit)")
    quick = sub.add_parser("quick")
    quick.add_argument("--targets", default="", help="comma-separated point ids the user needs")
    long = sub.add_parser("long")
    long.add_argument("--weeks", type=int, required=True)
    long.add_argument("--per-day", type=float, default=2)
    long.add_argument("--start", help="YYYY-MM-DD, default: today")
    for p in (cram, quick, long):
        p.add_argument("tree", type=Path)
        p.add_argument("--out", type=Path)
    args = parser.parse_args(argv)

    tree = json.loads(args.tree.read_text(encoding="utf-8"))
    errors, _ = validate(tree, None)
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1
    lang = "zh" if str(tree.get("language", "zh")).startswith("zh") else "en"
    if args.route == "cram":
        if args.hours <= 0:
            print("ERROR: --hours must be positive")
            return 1
        now = dt.datetime.now().replace(minute=0, second=0, microsecond=0) + dt.timedelta(hours=1)
        start = dt.datetime.strptime(args.start, "%Y-%m-%d %H:%M") if args.start else now
        text = plan_cram(tree, args.hours, start, args.per_day, lang)
    elif args.route == "quick":
        text = plan_quick(tree, [t for t in args.targets.split(",") if t], lang)
    else:
        start = dt.date.fromisoformat(args.start) if args.start else dt.date.today()
        text = plan_long(tree, args.weeks, args.per_day, start, lang)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
