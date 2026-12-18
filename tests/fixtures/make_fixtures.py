#!/usr/bin/env python3
"""Build the self-written sample decks used by the tests and examples.

The content is written for this project (no real course slides), so it can be
shipped under the MIT license. Requires python-pptx; the PDF copy is made with
LibreOffice when it is installed.

    python tests/fixtures/make_fixtures.py
"""
import shutil
import subprocess
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt

HERE = Path(__file__).parent

SLIDES = [
    ("CPU 调度（第 5 章）", ["操作系统 · 进程管理", "本章目标：理解调度准则并会手算平均等待时间"], None),
    ("调度准则", ["CPU 利用率、吞吐量", "周转时间 = 完成时间 − 到达时间", "等待时间 = 周转时间 − 运行时间",
              "响应时间：从提交到第一次响应"], "考试重点：周转时间与等待时间的公式一定要会算。"),
    ("先来先服务 FCFS", ["按到达顺序运行，非抢占", "实现简单：一个 FIFO 队列",
                    "护航效应（convoy effect）：短进程排在长进程后面"], None),
    ("最短作业优先 SJF", ["选择下一个 CPU 区间最短的进程", "在平均等待时间上是最优的",
                     "难点：无法提前知道下一个 CPU 区间长度，只能预测",
                     "抢占式版本称为 SRTF"], "注意：SJF 最优的前提是所有进程同时到达。"),
    ("例题：FCFS 与 SJF", ["P1=24, P2=3, P3=3，同时到达", "FCFS 平均等待时间 = (0+24+27)/3 = 17",
                       "SJF 平均等待时间 = (6+0+3)/3 = 3"], "这类手算题每年都考。"),
    ("时间片轮转 RR", ["每个进程运行一个时间片 q 后回到就绪队列末尾", "q 太大 → 退化为 FCFS",
                   "q 太小 → 上下文切换开销过大"], None),
    ("优先级调度", ["数字越小优先级越高（本课约定）", "问题：饥饿（starvation）",
                "解决：老化（aging），等待越久优先级越高"], None),
    ("", [], None),  # an image-only slide: the tests expect it to be reported as unread
    ("本章小结", ["FCFS 简单但有护航效应", "SJF 平均等待时间最优", "RR 适合分时系统",
              "优先级调度要用老化防止饥饿"], "期末会考调度算法的比较。"),
]

BOLD_TERMS = {"周转时间", "等待时间", "护航效应", "饥饿", "老化", "SJF"}

# A longer English deck, shipped as PDF only (speaker notes do not survive PDF export,
# so exam hints are on the slides themselves).
DSA_SLIDES = [
    ("CS201 Data Structures · Weeks 6–7: Sorting and Graphs", ["Lecture notes written for the EzStudy project",
     "Goal: choose and trace sorting and graph algorithms"], None),
    ("Why sorting matters", ["Many problems get easier on sorted data: binary search, duplicates, merging",
     "We compare algorithms by time, extra space and stability"], None),
    ("Insertion sort", ["Grow a sorted prefix; insert the next element by shifting larger ones right",
     "Best case O(n) on sorted input, worst case O(n^2)", "Stable and in-place",
     "Midterm: you must trace insertion sort by hand"], None),
    ("Merge sort", ["Divide and conquer: sort both halves, then merge", "T(n) = 2T(n/2) + O(n) = O(n log n) in every case",
     "Stable; needs O(n) extra space for merging"], None),
    ("Quicksort", ["Partition around a pivot, then sort both sides", "This course uses Lomuto partition: the last element is the pivot",
     "Average O(n log n); worst O(n^2), e.g. already sorted input with a last-element pivot",
     "In-place but not stable", "Exam: trace one partition step"], None),
    ("Comparing sorting algorithms", ["Insertion: O(n) best, O(n^2) average and worst, stable",
     "Merge: O(n log n) always, stable, O(n) extra space", "Quick: O(n log n) average, O(n^2) worst, not stable",
     "This comparison table is examined every year"], None),
    ("Lower bound for comparison sorts", ["Any comparison sort needs Ω(n log n) comparisons in the worst case",
     "Proof idea: a decision tree with n! leaves has height at least log2(n!)"], None),
    ("Graph representations", ["Adjacency matrix: O(V^2) space, O(1) edge lookup",
     "Adjacency list: O(V + E) space, good for sparse graphs"], None),
    ("Breadth-first search (BFS)", ["Uses a queue; visits vertices in order of distance from the source",
     "Finds shortest paths in unweighted graphs", "Running time O(V + E) with adjacency lists"], None),
    ("Depth-first search (DFS)", ["Uses recursion (or a stack); goes deep before backtracking",
     "Records discovery and finish times", "Running time O(V + E)",
     "In exams, visit neighbours in alphabetical order unless told otherwise"], None),
    ("Topological sort", ["Only for directed acyclic graphs (DAGs)", "Order vertices by decreasing DFS finish time",
     "Alternative: Kahn's algorithm repeatedly removes vertices with in-degree 0"], None),
    ("Dijkstra's algorithm", ["Single-source shortest paths with non-negative edge weights",
     "Repeatedly settle the unsettled vertex with the smallest distance, then relax its edges",
     "O((V + E) log V) with a binary heap", "Final exam: run Dijkstra by hand and show the distance table"], None),
    ("Worked example: Dijkstra", ["Edges: A-B 4, A-C 1, C-B 2, B-D 1, C-D 5, D-E 3 (undirected)", "Source A",
     "Settle order: A(0), C(1), B(3), D(4), E(7)"], None),
    ("Common mistakes", ["Forgetting that Dijkstra fails with negative weights",
     "Using a stack instead of a queue for BFS", "Calling quicksort stable"], None),
    ("Summary", ["Know the complexity table for the three sorts", "Trace insertion sort and one quicksort partition",
     "Give BFS and DFS orders", "Run Dijkstra and fill the distance table"], None),
]
DSA_BOLD = {"Lomuto", "stable", "BFS", "DFS", "Dijkstra", "O(n log n)", "non-negative"}


def build_pptx(path: Path, slides=None, bold_terms=None) -> None:
    slides = SLIDES if slides is None else slides
    bold_terms = BOLD_TERMS if bold_terms is None else bold_terms
    prs = Presentation()
    for title, bullets, notes in slides:
        if not title:
            slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
            # A drawn shape with no text stands in for a picture of a diagram.
            slide.shapes.add_shape(1, Inches(1), Inches(1), Inches(4), Inches(3))
            continue
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = title
        body = slide.placeholders[1].text_frame
        body.clear()
        for i, line in enumerate(bullets):
            para = body.paragraphs[0] if i == 0 else body.add_paragraph()
            # Put the bold terms in their own runs, as a teacher's bolding would be.
            rest = line
            while rest:
                hit = min(((rest.find(t), t) for t in bold_terms if t in rest), default=None)
                if hit is None:
                    para.add_run().text = rest
                    break
                pos, term = hit
                if pos:
                    para.add_run().text = rest[:pos]
                run = para.add_run()
                run.text = term
                run.font.bold = True
                rest = rest[pos + len(term):]
            for run in para.runs:
                run.font.size = Pt(20)
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
    prs.save(path)


def to_pdf(pptx_path: Path) -> bool:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        print("LibreOffice not found: skipped the PDF copy")
        return False
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(pptx_path.parent),
                    str(pptx_path)], check=True, capture_output=True, timeout=180)
    print(f"wrote {pptx_path.with_suffix('.pdf')}")
    return True


def build_dsa() -> None:
    """dsa-sorting-graphs.pdf: the PPTX is only an intermediate step."""
    tmp = HERE / "dsa-sorting-graphs.pptx"
    build_pptx(tmp, DSA_SLIDES, DSA_BOLD)
    if to_pdf(tmp):
        tmp.unlink()


def main() -> None:
    pptx_path = HERE / "os-scheduling.pptx"
    build_pptx(pptx_path)
    print(f"wrote {pptx_path}")
    to_pdf(pptx_path)
    build_dsa()


if __name__ == "__main__":
    main()
