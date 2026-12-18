#!/usr/bin/env python3
"""Run a textbook algorithm on a small input and record every step for a step-by-step page.

The steps come from actually running the algorithm, so the picture cannot drift from
the real behaviour. Output: an interactive HTML page (prev / next / play, keyboard
arrows) and a Markdown step table that works in plain chat.

  algo_steps.py bubble|selection|insertion|quick|merge --data 5,2,9,1
  algo_steps.py binary-search --data 1,3,5,7,9 --target 7
  algo_steps.py bfs|dfs --graph "A-B,A-C,B-D" --start A [--directed]
  algo_steps.py dijkstra --graph "A-B:4,A-C:1,C-B:2" --start A [--directed]
  algo_steps.py lcs --a ABCBDA --b BDCABA
  algo_steps.py knapsack --weights 1,3,4 --values 15,20,30 --capacity 4
  algo_steps.py custom --steps steps.json      # steps written by hand, validated first

Common options: --out page.html, --md steps.md, --lang zh|en, --title TEXT.
Standard library only.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from _common import md_cell, read_json, render_template, write_outputs

MAX_STEPS = 600
MAX_GRAPH_NODES = 12

# ------------------------------------------------------------------ text

T = {
    "zh": {
        "start": "初始状态", "done": "完成", "compare": "比较 a[{i}]={x} 和 a[{j}]={y}",
        "swap": "交换 a[{i}] 和 a[{j}]", "noswap": "{x} ≤ {y}，不交换", "pass_done": "第 {k} 趟结束，a[{i}] 已就位",
        "early": "这一趟没有交换，提前结束", "min_new": "新的最小值 a[{j}]={x}", "min_keep": "a[{j}]={x} 不比当前最小值小",
        "sel_swap": "把最小值 a[{m}] 换到位置 {i}", "ins_key": "取出 key = a[{i}] = {x}",
        "ins_shift": "a[{j}]={x} > key，右移一位", "ins_place": "key 放到位置 {j}",
        "q_range": "处理区间 [{lo}, {hi}]", "q_pivot": "选最后一个元素 a[{hi}]={x} 作为枢轴",
        "q_le": "a[{j}]={x} ≤ 枢轴，换到左侧位置 {i}", "q_gt": "a[{j}]={x} > 枢轴，留在右侧",
        "q_place": "枢轴放到最终位置 {i}", "q_single": "区间 [{lo}, {hi}] 只有不超过一个元素，已有序",
        "m_split": "拆分 [{lo}, {hi}]，中点 {mid}", "m_take": "取 {x}（来自{side}半）写到位置 {k}",
        "m_left": "左", "m_right": "右", "m_merged": "[{lo}, {hi}] 合并完成",
        "b_mid": "lo={lo}, hi={hi}, mid={mid}，a[mid]={x}", "b_found": "a[{mid}]={x} 等于目标，找到",
        "b_right": "{x} < 目标，去右半：lo = {nlo}", "b_left": "{x} > 目标，去左半：hi = {nhi}",
        "b_miss": "lo > hi，目标不存在",
        "g_start": "从 {s} 出发", "g_visit": "访问 {u}", "g_edge": "检查边 {u}→{v}",
        "g_push": "{v} 未访问，加入{fr}", "g_seen": "{v} 已访问或已在{fr}中，跳过",
        "queue": "队列", "stack": "栈", "g_back": "{u} 的邻居都处理完，回退",
        "d_pick": "选出未确定的点中距离最小的 {u}（{d}），确定", "d_relax": "松弛 {u}→{v}：{old} → {new}",
        "d_keep": "{u}→{v}：{d1} ≥ {old}，不更新", "d_unreach": "剩下的点不可达",
        "l_match": "a[{i}]=b[{j}]='{c}'，左上 + 1 = {v}", "l_max": "'{x}' ≠ '{y}'，取上方和左方较大者 = {v}",
        "l_back": "回溯得到 LCS = \"{s}\"（长度 {n}）",
        "k_skip": "物品 {i} 重 {w} > 容量 {c}，只能不选：{v}",
        "k_choose": "物品 {i}：不选 {a}，选 {b}，取 {v}",
        "k_back": "选中物品 {items}，总价值 {v}",
        "lomuto": "按 Lomuto 划分（最后一个元素作枢轴）。课本若用 Hoare 划分，中间步骤会不同，最终结果相同。",
        "nb_order": "邻居按字母或数字顺序访问；题目若规定了别的顺序，以题目为准。",
        "lcs_tie": "回溯时两边相等优先向上，所以并列时可能得到另一条同长度的 LCS。",
        "md_step": "步", "md_state": "状态", "md_caption": "说明", "md_current": "当前", "md_visited": "已访问",
        "md_dist": "距离",
    },
    "en": {
        "start": "Initial state", "done": "Done", "compare": "Compare a[{i}]={x} and a[{j}]={y}",
        "swap": "Swap a[{i}] and a[{j}]", "noswap": "{x} ≤ {y}, no swap", "pass_done": "Pass {k} done, a[{i}] is in place",
        "early": "No swap in this pass, stop early", "min_new": "New minimum a[{j}]={x}", "min_keep": "a[{j}]={x} is not smaller",
        "sel_swap": "Move the minimum a[{m}] to position {i}", "ins_key": "Take key = a[{i}] = {x}",
        "ins_shift": "a[{j}]={x} > key, shift right", "ins_place": "Put key at position {j}",
        "q_range": "Partition [{lo}, {hi}]", "q_pivot": "Pivot is the last element a[{hi}]={x}",
        "q_le": "a[{j}]={x} ≤ pivot, move to the left part at {i}", "q_gt": "a[{j}]={x} > pivot, stays right",
        "q_place": "Pivot goes to its final position {i}", "q_single": "[{lo}, {hi}] has at most one element",
        "m_split": "Split [{lo}, {hi}] at {mid}", "m_take": "Take {x} from the {side} half into position {k}",
        "m_left": "left", "m_right": "right", "m_merged": "[{lo}, {hi}] merged",
        "b_mid": "lo={lo}, hi={hi}, mid={mid}, a[mid]={x}", "b_found": "a[{mid}]={x} equals the target",
        "b_right": "{x} < target, go right: lo = {nlo}", "b_left": "{x} > target, go left: hi = {nhi}",
        "b_miss": "lo > hi, target not present",
        "g_start": "Start at {s}", "g_visit": "Visit {u}", "g_edge": "Edge {u}→{v}",
        "g_push": "{v} not visited, add to the {fr}", "g_seen": "{v} already visited or in the {fr}, skip",
        "queue": "queue", "stack": "stack", "g_back": "All neighbours of {u} done, backtrack",
        "d_pick": "Closest unsettled vertex is {u} ({d}), settle it", "d_relax": "Relax {u}→{v}: {old} → {new}",
        "d_keep": "{u}→{v}: {d1} ≥ {old}, no update", "d_unreach": "The remaining vertices are unreachable",
        "l_match": "a[{i}]=b[{j}]='{c}', diagonal + 1 = {v}", "l_max": "'{x}' ≠ '{y}', max of up and left = {v}",
        "l_back": "Backtrack: LCS = \"{s}\" (length {n})",
        "k_skip": "Item {i} weighs {w} > capacity {c}, skip it: {v}",
        "k_choose": "Item {i}: skip {a}, take {b}, keep {v}",
        "k_back": "Chosen items {items}, total value {v}",
        "lomuto": "Lomuto partition (last element as pivot). Hoare partition gives different middle steps and the same result.",
        "nb_order": "Neighbours are visited in alphabetical or numeric order; follow the question if it says otherwise.",
        "lcs_tie": "Backtracking prefers up on ties, so another LCS of the same length may exist.",
        "md_step": "Step", "md_state": "State", "md_caption": "Note", "md_current": "Current", "md_visited": "Visited",
        "md_dist": "Distance",
    },
}

PSEUDO = {
    "bubble": ["for i = 0 .. n-2:", "  swapped = false", "  for j = 0 .. n-2-i:", "    if a[j] > a[j+1]:",
               "      swap(a[j], a[j+1]); swapped = true", "  if not swapped: break"],
    "selection": ["for i = 0 .. n-2:", "  m = i", "  for j = i+1 .. n-1:", "    if a[j] < a[m]: m = j",
                  "  swap(a[i], a[m])"],
    "insertion": ["for i = 1 .. n-1:", "  key = a[i]; j = i - 1", "  while j >= 0 and a[j] > key:",
                  "    a[j+1] = a[j]; j = j - 1", "  a[j+1] = key"],
    "quick": ["quicksort(a, lo, hi):", "  if lo < hi:", "    p = partition(a, lo, hi)",
              "    quicksort(a, lo, p-1); quicksort(a, p+1, hi)", "partition(a, lo, hi):",
              "  pivot = a[hi]; i = lo", "  for j = lo .. hi-1:", "    if a[j] <= pivot: swap(a[i], a[j]); i = i + 1",
              "  swap(a[i], a[hi]); return i"],
    "merge": ["mergesort(a, lo, hi):", "  if lo >= hi: return", "  mid = (lo + hi) // 2",
              "  mergesort(a, lo, mid); mergesort(a, mid+1, hi)", "  merge a[lo..mid] and a[mid+1..hi]:",
              "    take the smaller head (left on ties) until both are empty"],
    "binary-search": ["lo = 0; hi = n - 1", "while lo <= hi:", "  mid = (lo + hi) // 2",
                      "  if a[mid] == target: return mid", "  if a[mid] < target: lo = mid + 1",
                      "  else: hi = mid - 1", "return -1"],
    "bfs": ["visited = {s}; queue = [s]", "while queue:", "  u = queue.pop_front(); visit(u)",
            "  for v in neighbours(u):", "    if v not in visited:", "      visited.add(v); queue.push_back(v)"],
    "dfs": ["dfs(u):", "  visited.add(u); visit(u)", "  for v in neighbours(u):", "    if v not in visited:",
            "      dfs(v)"],
    "dijkstra": ["dist[s] = 0; dist[others] = ∞", "while some vertex is unsettled:",
                 "  u = unsettled vertex with the smallest dist; settle u", "  for each edge u→v with weight w:",
                 "    if dist[u] + w < dist[v]: dist[v] = dist[u] + w; prev[v] = u"],
    "lcs": ["for i = 1 .. m: for j = 1 .. n:", "  if a[i] == b[j]: c[i][j] = c[i-1][j-1] + 1",
            "  else: c[i][j] = max(c[i-1][j], c[i][j-1])", "backtrack from c[m][n]"],
    "knapsack": ["for i = 1 .. n: for w = 0 .. W:", "  if wt[i] > w: dp[i][w] = dp[i-1][w]",
                 "  else: dp[i][w] = max(dp[i-1][w], dp[i-1][w-wt[i]] + val[i])", "backtrack from dp[n][W]"],
}

NAMES = {
    "zh": {"bubble": "冒泡排序", "selection": "选择排序", "insertion": "插入排序", "quick": "快速排序",
           "merge": "归并排序", "binary-search": "二分查找", "bfs": "广度优先搜索 BFS", "dfs": "深度优先搜索 DFS",
           "dijkstra": "Dijkstra 最短路径", "lcs": "最长公共子序列 LCS", "knapsack": "0/1 背包"},
    "en": {"bubble": "Bubble sort", "selection": "Selection sort", "insertion": "Insertion sort", "quick": "Quicksort",
           "merge": "Merge sort", "binary-search": "Binary search", "bfs": "Breadth-first search", "dfs": "Depth-first search",
           "dijkstra": "Dijkstra shortest paths", "lcs": "Longest common subsequence", "knapsack": "0/1 knapsack"},
}


class Recorder:
    def __init__(self, lang: str):
        self.t = T[lang]
        self.steps: list[dict] = []

    def add(self, line: int | None, key: str, **kw) -> dict:
        if len(self.steps) >= MAX_STEPS:
            raise SystemExit(f"ERROR: more than {MAX_STEPS} steps. Use a smaller input (exam examples are small).")
        fmt = {k: v for k, v in kw.items() if not isinstance(v, (list, dict, set, tuple))}
        step = {"line": line, "caption": self.t[key].format(**fmt) if key in self.t else key}
        self.steps.append(step)
        return step


# ------------------------------------------------------------------ arrays

def _arr_step(rec: Recorder, a: list, line, key, sorted_idx=(), **hl) -> None:
    step = rec.add(line, key, **hl)
    step["array"] = list(a)
    step["sorted"] = sorted(set(sorted_idx))
    for k in ("compare", "swap", "range", "pointers", "pivot", "write", "found"):
        if k in hl:
            step[k] = hl[k]


def run_bubble(a: list, rec: Recorder) -> None:
    n, done = len(a), set()
    _arr_step(rec, a, None, "start")
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            _arr_step(rec, a, 4, "compare", done, i=j, j=j + 1, x=a[j], y=a[j + 1], compare=[j, j + 1])
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                _arr_step(rec, a, 5, "swap", done, i=j, j=j + 1, swap=[j, j + 1])
        done.add(n - 1 - i)
        _arr_step(rec, a, 3, "pass_done", done, k=i + 1, i=n - 1 - i)
        if not swapped:
            done.update(range(n))
            _arr_step(rec, a, 6, "early", done)
            break
    done.update(range(n))
    _arr_step(rec, a, None, "done", done)


def run_selection(a: list, rec: Recorder) -> None:
    n, done = len(a), set()
    _arr_step(rec, a, None, "start")
    for i in range(n - 1):
        m = i
        for j in range(i + 1, n):
            if a[j] < a[m]:
                m = j
                _arr_step(rec, a, 4, "min_new", done, j=j, x=a[j], compare=[j], pointers={"i": i, "m": m})
            else:
                _arr_step(rec, a, 4, "min_keep", done, j=j, x=a[j], compare=[j], pointers={"i": i, "m": m})
        a[i], a[m] = a[m], a[i]
        done.add(i)
        _arr_step(rec, a, 5, "sel_swap", done, m=m, i=i, swap=[i, m] if i != m else [i])
    done.update(range(n))
    _arr_step(rec, a, None, "done", done)


def run_insertion(a: list, rec: Recorder) -> None:
    n = len(a)
    _arr_step(rec, a, None, "start", [0])
    for i in range(1, n):
        key, j = a[i], i - 1
        _arr_step(rec, a, 2, "ins_key", range(i), i=i, x=key, pointers={"i": i})
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            _arr_step(rec, a, 4, "ins_shift", range(i), j=j, x=a[j], write=[j + 1], pointers={"j": j})
            j -= 1
        a[j + 1] = key
        _arr_step(rec, a, 5, "ins_place", range(i + 1), j=j + 1, write=[j + 1])
    _arr_step(rec, a, None, "done", range(n))


def run_quick(a: list, rec: Recorder) -> None:
    done: set[int] = set()
    _arr_step(rec, a, None, "start")

    def qs(lo: int, hi: int) -> None:
        if lo >= hi:
            if lo == hi:
                done.add(lo)
            if lo <= hi:
                _arr_step(rec, a, 2, "q_single", done, lo=lo, hi=hi, range=[lo, hi])
            return
        _arr_step(rec, a, 3, "q_range", done, lo=lo, hi=hi, range=[lo, hi])
        pivot, i = a[hi], lo
        _arr_step(rec, a, 6, "q_pivot", done, hi=hi, x=pivot, range=[lo, hi], pivot=hi)
        for j in range(lo, hi):
            if a[j] <= pivot:
                x = a[j]
                a[i], a[j] = a[j], a[i]
                _arr_step(rec, a, 8, "q_le", done, j=j, x=x, i=i, range=[lo, hi], pivot=hi,
                          swap=[i, j] if i != j else [i], pointers={"i": i + 1, "j": j})
                i += 1
            else:
                _arr_step(rec, a, 8, "q_gt", done, j=j, x=a[j], range=[lo, hi], pivot=hi, compare=[j],
                          pointers={"i": i, "j": j})
        a[i], a[hi] = a[hi], a[i]
        done.add(i)
        _arr_step(rec, a, 9, "q_place", done, i=i, range=[lo, hi], swap=[i, hi] if i != hi else [i])
        qs(lo, i - 1)
        qs(i + 1, hi)

    qs(0, len(a) - 1)
    _arr_step(rec, a, None, "done", range(len(a)))


def run_merge(a: list, rec: Recorder) -> None:
    _arr_step(rec, a, None, "start")
    t = rec.t

    def ms(lo: int, hi: int) -> None:
        if lo >= hi:
            return
        mid = (lo + hi) // 2
        _arr_step(rec, a, 3, "m_split", (), lo=lo, hi=hi, mid=mid, range=[lo, hi], pointers={"mid": mid})
        ms(lo, mid)
        ms(mid + 1, hi)
        left, right = a[lo:mid + 1], a[mid + 1:hi + 1]
        i = j = 0
        for k in range(lo, hi + 1):
            if j >= len(right) or (i < len(left) and left[i] <= right[j]):
                a[k], side = left[i], t["m_left"]
                i += 1
            else:
                a[k], side = right[j], t["m_right"]
                j += 1
            _arr_step(rec, a, 6, "m_take", (), x=a[k], side=side, k=k, range=[lo, hi], write=[k])
        _arr_step(rec, a, 5, "m_merged", (), lo=lo, hi=hi, range=[lo, hi])

    ms(0, len(a) - 1)
    _arr_step(rec, a, None, "done", range(len(a)))


def run_binary_search(a: list, target, rec: Recorder) -> None:
    if a != sorted(a):
        raise SystemExit("ERROR: binary search needs sorted data")
    lo, hi = 0, len(a) - 1
    _arr_step(rec, a, 1, "start", pointers={"lo": lo, "hi": hi})
    while lo <= hi:
        mid = (lo + hi) // 2
        _arr_step(rec, a, 3, "b_mid", lo=lo, hi=hi, mid=mid, x=a[mid], range=[lo, hi], compare=[mid],
                  pointers={"lo": lo, "mid": mid, "hi": hi})
        if a[mid] == target:
            _arr_step(rec, a, 4, "b_found", mid=mid, x=a[mid], found=[mid], pointers={"mid": mid})
            return
        if a[mid] < target:
            _arr_step(rec, a, 5, "b_right", x=a[mid], nlo=mid + 1, range=[mid + 1, hi], pointers={"lo": mid + 1, "hi": hi})
            lo = mid + 1
        else:
            _arr_step(rec, a, 6, "b_left", x=a[mid], nhi=mid - 1, range=[lo, mid - 1], pointers={"lo": lo, "hi": mid - 1})
            hi = mid - 1
    _arr_step(rec, a, 7, "b_miss")


# ------------------------------------------------------------------ graphs

def _node_key(name: str):
    return (0, int(name), "") if name.lstrip("-").isdigit() else (1, 0, name)


def parse_graph(spec: str, directed: bool) -> tuple[list[str], list[tuple[str, str, float | None]]]:
    nodes: list[str] = []
    edges: list[tuple[str, str, float | None]] = []
    for part in [p.strip() for p in spec.split(",") if p.strip()]:
        weight = None
        if ":" in part:
            part, w = part.rsplit(":", 1)
            try:
                weight = float(w)
            except ValueError:
                raise SystemExit(f"ERROR: bad weight in '{part}:{w}'")
            if weight < 0:
                raise SystemExit("ERROR: Dijkstra does not work with negative weights")
            weight = int(weight) if weight.is_integer() else weight
        if "-" not in part:
            nodes.append(part)          # an isolated vertex
            continue
        u, v = [x.strip() for x in part.split("-", 1)]
        if not u or not v:
            raise SystemExit(f"ERROR: bad edge '{part}' (write it as A-B or A-B:3)")
        edges.append((u, v, weight))
        nodes += [u, v]
    nodes = sorted(set(nodes), key=_node_key)
    if len(nodes) > MAX_GRAPH_NODES:
        raise SystemExit(f"ERROR: {len(nodes)} vertices; keep it to {MAX_GRAPH_NODES} or fewer so the picture stays readable")
    return nodes, edges


def adjacency(nodes, edges, directed: bool) -> dict[str, list[tuple[str, float | None]]]:
    adj: dict[str, list] = {n: [] for n in nodes}
    for u, v, w in edges:
        adj[u].append((v, w))
        if not directed:
            adj[v].append((u, w))
    for n in adj:
        adj[n].sort(key=lambda e: _node_key(e[0]))
    return adj


def layout(nodes: list[str]) -> dict[str, list[float]]:
    """Vertices on a circle, first vertex at the top, clockwise."""
    n = len(nodes)
    if n == 1:
        return {nodes[0]: [0.5, 0.5]}
    return {v: [round(0.5 + 0.4 * math.sin(2 * math.pi * k / n), 3),
                round(0.5 - 0.4 * math.cos(2 * math.pi * k / n), 3)] for k, v in enumerate(nodes)}


def _g_step(rec, line, key, visited, frontier=None, current=None, edge=None, labels=None, done=None, **kw):
    step = rec.add(line, key, **kw)
    step.update({"visited": list(visited), "frontier": list(frontier or []), "current": current, "edge": edge})
    if labels is not None:
        step["labels"] = dict(labels)
    if done is not None:
        step["done"] = list(done)
    return step


def run_bfs(adj, s, rec: Recorder) -> None:
    fr = rec.t["queue"]
    visited, order, queue = {s}, [], [s]
    _g_step(rec, 1, "g_start", order, queue, s=s)
    while queue:
        u = queue.pop(0)
        order.append(u)
        _g_step(rec, 3, "g_visit", order, queue, current=u, u=u)
        for v, _ in adj[u]:
            if v not in visited:
                visited.add(v)
                queue.append(v)
                _g_step(rec, 6, "g_push", order, queue, current=u, edge=[u, v], v=v, fr=fr)
            else:
                _g_step(rec, 5, "g_seen", order, queue, current=u, edge=[u, v], v=v, fr=fr)
    _g_step(rec, None, "done", order)


def run_dfs(adj, s, rec: Recorder) -> None:
    fr = rec.t["stack"]
    visited: set[str] = set()
    order: list[str] = []
    stack: list[str] = []
    _g_step(rec, 1, "g_start", order, s=s)

    def dfs(u: str) -> None:
        visited.add(u)
        order.append(u)
        stack.append(u)
        _g_step(rec, 2, "g_visit", order, stack, current=u, u=u)
        for v, _ in adj[u]:
            if v not in visited:
                _g_step(rec, 5, "g_push", order, stack, current=u, edge=[u, v], v=v, fr=fr)
                dfs(v)
            else:
                _g_step(rec, 4, "g_seen", order, stack, current=u, edge=[u, v], v=v, fr=fr)
        stack.pop()
        _g_step(rec, 3, "g_back", order, stack, current=stack[-1] if stack else None, u=u)

    dfs(s)
    _g_step(rec, None, "done", order)


def run_dijkstra(adj, nodes, s, rec: Recorder) -> None:
    inf = float("inf")
    dist = {n: inf for n in nodes}
    dist[s] = 0
    settled: list[str] = []
    fmt = lambda d: "∞" if d == inf else str(d)  # noqa: E731
    labels = lambda: {n: fmt(d) for n, d in dist.items()}  # noqa: E731
    _g_step(rec, 1, "g_start", settled, labels=labels(), done=settled, s=s)
    while len(settled) < len(nodes):
        cand = [n for n in nodes if n not in settled]
        u = min(cand, key=lambda n: (dist[n], _node_key(n)))
        if dist[u] == inf:
            _g_step(rec, 3, "d_unreach", settled, labels=labels(), done=settled)
            break
        settled.append(u)
        _g_step(rec, 3, "d_pick", settled, current=u, labels=labels(), done=settled, u=u, d=fmt(dist[u]))
        for v, w in adj[u]:
            if v in settled:
                continue
            w = 1 if w is None else w
            new = dist[u] + w
            if new < dist[v]:
                old = dist[v]
                dist[v] = new
                _g_step(rec, 5, "d_relax", settled, current=u, edge=[u, v], labels=labels(), done=settled,
                        u=u, v=v, old=fmt(old), new=fmt(new))
            else:
                _g_step(rec, 5, "d_keep", settled, current=u, edge=[u, v], labels=labels(), done=settled,
                        u=u, v=v, d1=fmt(new), old=fmt(dist[v]))
    _g_step(rec, None, "done", settled, labels=labels(), done=settled)


# ------------------------------------------------------------------ DP tables

def _t_step(rec, line, key, cells, current=None, sources=None, path=None, **kw):
    step = rec.add(line, key, **kw)
    step["cells"] = [row[:] for row in cells]
    step["current"] = current
    step["sources"] = sources or []
    if path:
        step["path"] = path
    return step


def run_lcs(a: str, b: str, rec: Recorder) -> tuple[list, list]:
    m, n = len(a), len(b)
    c: list[list] = [[0] * (n + 1)] + [[0] + [""] * n for _ in range(m)]
    _t_step(rec, None, "start", c)
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                c[i][j] = c[i - 1][j - 1] + 1
                _t_step(rec, 2, "l_match", c, [i, j], [[i - 1, j - 1]], i=i, j=j, c=a[i - 1], v=c[i][j])
            else:
                c[i][j] = max(c[i - 1][j], c[i][j - 1])
                _t_step(rec, 3, "l_max", c, [i, j], [[i - 1, j], [i, j - 1]], x=a[i - 1], y=b[j - 1], v=c[i][j])
    i, j, path, out = m, n, [], []
    while i > 0 and j > 0:
        path.append([i, j])
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            i, j = i - 1, j - 1
        elif c[i - 1][j] >= c[i][j - 1]:
            i -= 1
        else:
            j -= 1
    s = "".join(reversed(out))
    _t_step(rec, 4, "l_back", c, path=path, s=s, n=len(s))
    return [""] + list(a), [""] + list(b)


def run_knapsack(weights: list[int], values: list, cap: int, rec: Recorder) -> tuple[list, list]:
    n = len(weights)
    if len(values) != n:
        raise SystemExit("ERROR: --weights and --values need the same number of items")
    if any(w <= 0 for w in weights) or cap < 0:
        raise SystemExit("ERROR: weights must be positive and the capacity non-negative")
    dp: list[list] = [[0] * (cap + 1)] + [[""] * (cap + 1) for _ in range(n)]
    _t_step(rec, None, "start", dp)
    for i in range(1, n + 1):
        wt, val = weights[i - 1], values[i - 1]
        for w in range(cap + 1):
            if wt > w:
                dp[i][w] = dp[i - 1][w]
                _t_step(rec, 2, "k_skip", dp, [i, w], [[i - 1, w]], i=i, w=wt, c=w, v=dp[i][w])
            else:
                skip, take = dp[i - 1][w], dp[i - 1][w - wt] + val
                dp[i][w] = max(skip, take)
                _t_step(rec, 3, "k_choose", dp, [i, w], [[i - 1, w], [i - 1, w - wt]], i=i, a=skip, b=take, v=dp[i][w])
    w, chosen, path = cap, [], []
    for i in range(n, 0, -1):
        path.append([i, w])
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(i)
            w -= weights[i - 1]
    chosen.reverse()
    _t_step(rec, 4, "k_back", dp, path=path, items=", ".join(map(str, chosen)) or "—", v=dp[n][cap])
    rows = ["0"] + [f"{i} (w{weights[i-1]}, v{values[i-1]})" for i in range(1, n + 1)]
    return rows, [str(c) for c in range(cap + 1)]


# ------------------------------------------------------------------ custom steps

KINDS = {"array": "array", "graph": "visited", "table": "cells"}


def validate_custom(data: dict) -> list[str]:
    errs = []
    kind = data.get("kind")
    if kind not in KINDS:
        return [f"kind must be one of {sorted(KINDS)}"]
    steps = data.get("steps")
    if not isinstance(steps, list) or not steps:
        return ["steps must be a non-empty list"]
    if len(steps) > MAX_STEPS:
        errs.append(f"more than {MAX_STEPS} steps")
    for k, s in enumerate(steps, 1):
        if not isinstance(s, dict) or not s.get("caption"):
            errs.append(f"step {k}: needs a caption")
            continue
        if KINDS[kind] not in s:
            errs.append(f"step {k}: a {kind} step needs '{KINDS[kind]}'")
    if kind == "graph":
        nodes = data.get("nodes") or []
        if not nodes:
            errs.append("a graph needs 'nodes'")
        known = set(nodes)
        for u, v, *_ in data.get("edges", []):
            if u not in known or v not in known:
                errs.append(f"edge {u}-{v} uses an unknown vertex")
    if kind == "table":
        for k, s in enumerate(steps, 1):
            if "cells" in s and not all(isinstance(r, list) for r in s["cells"]):
                errs.append(f"step {k}: cells must be a list of rows")
    pseudo = data.get("pseudocode") or []
    for k, s in enumerate(steps, 1):
        line = s.get("line") if isinstance(s, dict) else None
        if line is not None and not (isinstance(line, int) and 1 <= line <= len(pseudo)):
            errs.append(f"step {k}: line {line} is not a pseudocode line")
    return errs


# ------------------------------------------------------------------ Markdown fallback

def to_markdown(page: dict) -> str:
    t = T[page["lang"]]
    out = [f"### {page['title']}", ""]
    if page.get("notes"):
        out += [f"> {n}" for n in page["notes"]] + [""]
    steps = page["steps"]
    if page["kind"] == "array":
        out += [f"| {t['md_step']} | {t['md_state']} | {t['md_caption']} |", "|---|---|---|"]
        for k, s in enumerate(steps):
            arr = []
            for i, x in enumerate(s["array"]):
                cell = str(x)
                if i in s.get("swap", []) or i in s.get("write", []):
                    cell = f"**{cell}**"
                elif i in s.get("compare", []):
                    cell = f"_{cell}_"
                arr.append(cell)
            out.append(f"| {k} | {md_cell(' '.join(arr))} | {md_cell(s['caption'])} |")
        out += ["", "**粗体** = 刚交换或写入，_斜体_ = 正在比较" if page["lang"] == "zh"
                else "**bold** = just swapped or written, _italic_ = being compared"]
    elif page["kind"] == "graph":
        has_dist = any("labels" in s for s in steps)
        head = [t["md_step"], t["md_current"], t["md_visited"]]
        if not has_dist:
            head.append(page.get("frontier_name", ""))
        if has_dist:
            head += [f"{t['md_dist']} {n}" for n in page["nodes"]]
        head.append(t["md_caption"])
        out += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        for k, s in enumerate(steps):
            row = [str(k), s.get("current") or "—", " ".join(s.get("visited", [])) or "—"]
            if not has_dist:
                row.append(" ".join(s.get("frontier", [])) or "—")
            if has_dist:
                row += [s.get("labels", {}).get(n, "") for n in page["nodes"]]
            row.append(s["caption"])
            out.append("| " + " | ".join(md_cell(x) for x in row) + " |")
    else:
        final = steps[-1]["cells"]
        rows, cols = page.get("row_labels") or [""] * len(final), page.get("col_labels") or [""] * len(final[0])
        path = {tuple(p) for p in steps[-1].get("path", [])}
        out += ["| | " + " | ".join(md_cell(c) for c in cols) + " |", "|---|" + "---|" * len(cols)]
        for r, row in enumerate(final):
            cells = [f"**{v}**" if (r, c) in path else str(v) for c, v in enumerate(row)]
            out.append(f"| {md_cell(rows[r])} | " + " | ".join(cells) + " |")
        out += ["", ("**粗体** = 回溯路径" if page["lang"] == "zh" else "**bold** = backtracking path"), ""]
        out.append(f"{steps[-1]['caption']}")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ main

def _ints(text: str) -> list:
    vals = []
    for x in text.split(","):
        x = x.strip()
        if not x:
            continue
        try:
            v = float(x)
        except ValueError:
            raise SystemExit(f"ERROR: '{x}' is not a number")
        vals.append(int(v) if v.is_integer() else v)
    return vals


def build(args) -> dict:
    lang, algo = args.lang, args.algorithm
    if algo == "custom":
        data = read_json(args.steps)
        errs = validate_custom(data)
        if errs:
            for e in errs:
                print(f"ERROR: {e}")
            raise SystemExit(f"{len(errs)} error(s): nothing was drawn.")
        data.setdefault("lang", lang)
        data.setdefault("title", args.title or "Steps")
        data.setdefault("pseudocode", [])
        data.setdefault("notes", [])
        if data["kind"] == "graph" and "positions" not in data:
            data["positions"] = layout(data["nodes"])
        return data

    rec = Recorder(lang)
    page = {"lang": lang, "algorithm": algo, "pseudocode": PSEUDO[algo], "notes": []}
    name = NAMES[lang][algo]
    if algo in ("bubble", "selection", "insertion", "quick", "merge", "binary-search"):
        if not args.data:
            raise SystemExit("ERROR: --data is required, e.g. --data 5,2,9,1")
        a = _ints(args.data)
        if not 1 <= len(a) <= 16:
            raise SystemExit("ERROR: use 1 to 16 values so every step stays readable")
        page.update(kind="array", input=list(a))
        if algo == "binary-search":
            if args.target is None:
                raise SystemExit("ERROR: --target is required")
            run_binary_search(a, _ints(args.target)[0], rec)
            name += f" · target {args.target}"
        else:
            {"bubble": run_bubble, "selection": run_selection, "insertion": run_insertion,
             "quick": run_quick, "merge": run_merge}[algo](a, rec)
        if algo == "quick":
            page["notes"].append(T[lang]["lomuto"])
    elif algo in ("bfs", "dfs", "dijkstra"):
        if not args.graph:
            raise SystemExit('ERROR: --graph is required, e.g. --graph "A-B,A-C,B-D"')
        nodes, edges = parse_graph(args.graph, args.directed)
        start = args.start or nodes[0]
        if start not in nodes:
            raise SystemExit(f"ERROR: start vertex {start} is not in the graph")
        adj = adjacency(nodes, edges, args.directed)
        page.update(kind="graph", nodes=nodes, edges=[[u, v, w] for u, v, w in edges], directed=args.directed,
                    positions=layout(nodes), weighted=any(w is not None for *_, w in edges))
        if algo == "bfs":
            run_bfs(adj, start, rec)
            page["frontier_name"] = T[lang]["queue"]
        elif algo == "dfs":
            run_dfs(adj, start, rec)
            page["frontier_name"] = T[lang]["stack"]
        else:
            run_dijkstra(adj, nodes, start, rec)
        page["notes"].append(T[lang]["nb_order"])
        name += f" · {start}"
    elif algo == "lcs":
        if not args.a or not args.b:
            raise SystemExit("ERROR: --a and --b are required")
        if len(args.a) > 12 or len(args.b) > 12:
            raise SystemExit("ERROR: keep both strings to 12 characters or fewer")
        rows, cols = run_lcs(args.a, args.b, rec)
        page.update(kind="table", row_labels=rows, col_labels=cols)
        page["notes"].append(T[lang]["lcs_tie"])
    elif algo == "knapsack":
        if not (args.weights and args.values and args.capacity is not None):
            raise SystemExit("ERROR: --weights, --values and --capacity are required")
        if args.capacity > 30 or len(_ints(args.weights)) > 8:
            raise SystemExit("ERROR: keep capacity ≤ 30 and items ≤ 8 so the table stays readable")
        rows, cols = run_knapsack(_ints(args.weights), _ints(args.values), args.capacity, rec)
        page.update(kind="table", row_labels=rows, col_labels=cols)
    page["title"] = args.title or name
    page["steps"] = rec.steps
    return page


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("algorithm", choices=sorted(PSEUDO) + ["custom"])
    parser.add_argument("--data", help="comma-separated numbers for array algorithms")
    parser.add_argument("--target", help="value to find (binary search)")
    parser.add_argument("--graph", help='edges such as "A-B,A-C:3"; a lone name adds an isolated vertex')
    parser.add_argument("--start", help="start vertex (default: the first one)")
    parser.add_argument("--directed", action="store_true")
    parser.add_argument("--a", help="first string (LCS)")
    parser.add_argument("--b", help="second string (LCS)")
    parser.add_argument("--weights", help="item weights (knapsack)")
    parser.add_argument("--values", help="item values (knapsack)")
    parser.add_argument("--capacity", type=int, help="capacity (knapsack)")
    parser.add_argument("--steps", type=Path, help="steps.json for 'custom'")
    parser.add_argument("--title")
    parser.add_argument("--lang", choices=["zh", "en"], default="zh")
    parser.add_argument("--out", type=Path, help="HTML page to write")
    parser.add_argument("--md", type=Path, help="Markdown step table to write")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = make_parser().parse_args(argv)

    page = build(args)
    html = render_template("algo-steps.html", page) if args.out else None
    write_outputs(html, to_markdown(page), args.out, args.md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
