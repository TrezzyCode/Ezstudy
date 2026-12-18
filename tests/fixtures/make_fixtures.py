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


def build_pptx(path: Path) -> None:
    prs = Presentation()
    for title, bullets, notes in SLIDES:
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
                hit = min(((rest.find(t), t) for t in BOLD_TERMS if t in rest), default=None)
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


def main() -> None:
    pptx_path = HERE / "os-scheduling.pptx"
    build_pptx(pptx_path)
    print(f"wrote {pptx_path}")
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if soffice:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(HERE),
                        str(pptx_path)], check=True, capture_output=True, timeout=180)
        print(f"wrote {HERE / 'os-scheduling.pdf'}")
    else:
        print("LibreOffice not found: skipped the PDF copy")


if __name__ == "__main__":
    main()
