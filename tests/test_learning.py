"""Tests for point cards, answer placement, the retest slots and the question dashboard.

    python -m unittest discover -s tests
"""
import datetime as dt
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "ezstudy" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import export_notes  # noqa: E402
import quiz  # noqa: E402
import study_plan  # noqa: E402

CARD_EN = """# Notes

## Block 1

### Round robin · p.5
- Keywords: time slice · preemption · ready queue
- Example: q=2 gives P1 P2 P1
- Exam cues: "time quantum"
- Self-test: what does RR become with a huge slice?

<details><summary>Answers</summary>

- FCFS (p.5).

</details>

### SJF · p.7
- Keywords: shortest first · starvation · optimal
- Example: P4 P1 P3 P2
- Exam cues: "optimal"
- Self-test: why is it optimal?

## Block 2

### FCFS · p.3
- 关键词：先来先服务 · 非抢占 · 护航效应
- 例子：P1=24 在前
- 题眼：“护航效应”
- 自测：什么是护航效应？
"""


def blocks(md: str) -> list:
    return export_notes.parse_markdown(md, Path("."))


class PointCardTest(unittest.TestCase):
    def test_field_lines_become_a_fields_block(self):
        fields = [b for b in blocks(CARD_EN) if b[0] == "fields"]
        self.assertEqual(len(fields), 3)
        keys = [r[0] for r in fields[0][1]]
        self.assertEqual(keys, ["kw", "ex", "cue", "test"])
        self.assertEqual(export_notes.keywords(fields[0][1][0][2]), ["time slice", "preemption", "ready queue"])
        self.assertEqual([r[1] for r in fields[2][1]], ["关键词", "例子", "题眼", "自测"])

    def test_ordinary_bullets_stay_a_list(self):
        b = blocks("- How: a queue\n- Cost: O(V + E)\n")
        self.assertEqual(b[0][0], "ul")

    def test_html_has_tags_and_confidence_boxes_in_the_notes_language(self):
        page = export_notes.to_html(blocks(CARD_EN), "Notes", "Course")
        self.assertIn('<span class="kw">time slice</span>', page)
        self.assertIn("No idea", page)
        self.assertIn("不确定", page)

    def test_answers_move_to_the_end_of_their_section(self):
        items = export_notes.notebook_layout(blocks(CARD_EN))
        kinds = [(i[0], i[1] if i[0] == "box" else None) for i in items]
        sec2 = kinds.index(("sec", None), 2)
        answer_at = kinds.index(("box", "answer"))
        self.assertLess(kinds.index(("box", "card")), answer_at)
        # after both cards of block 1, before block 2
        cards_before = [k for k in kinds[:answer_at] if k == ("box", "card")]
        self.assertEqual(len(cards_before), 2)
        self.assertLess(answer_at, sec2)
        answer = next(i for i in items if i[0] == "box" and i[1] == "answer")
        self.assertEqual(answer[2], 1)  # numbered like the card it answers

    def test_answers_after_a_self_test_box_stay_in_place(self):
        md = "# T\n\n## S\n\n### Self-test\n\n- Q1\n\n### Answers\n\n- A1\n"
        kinds = [i[1] for i in export_notes.notebook_layout(blocks(md)) if i[0] == "box"]
        self.assertEqual(kinds, ["test", "answer"])

    def test_lint_wants_three_keywords_and_a_self_test(self):
        md = "# T\n\n## S\n\n### P · p.1\n- Keywords: one · two\n- Example: x\n"
        probs = export_notes.lint_markdown(md, blocks(md))
        self.assertTrue(any("2 keyword" in p for p in probs))
        self.assertTrue(any("no self-test" in p for p in probs))
        self.assertEqual(export_notes.lint_markdown(CARD_EN, blocks(CARD_EN)), [])

    def test_language_sets_letter_spacing_scope(self):
        self.assertIn("lang='en'", export_notes.to_html(blocks(CARD_EN), "Notes", "C"))
        zh = "# 笔记\n\n路线：考前两天。\n"
        self.assertIn("lang='zh'", export_notes.to_html(blocks(zh), "笔记", "C"))

    def test_bold_label_inside_answers_stays_in_the_answer(self):
        md = CARD_EN.replace("<details><summary>Answers</summary>\n",
                             "<details><summary>Answers</summary>\n\n**Model answer (slide words)**\n")
        def kinds(text):
            items = export_notes.notebook_layout(blocks(text))
            return [it for it in items if it[0] == "box" and it[1] == "card"], \
                [it for it in items if it[0] == "box" and it[1] == "answer"]
        cards, answers = kinds(md)
        base_cards, base_answers = kinds(CARD_EN)
        self.assertEqual(len(cards), len(base_cards))
        self.assertEqual(len(answers), len(base_answers))
        self.assertIn("Model answer", "".join(export_notes._texts(answers[0][5])))

    def test_key_sentences_replace_keywords_and_need_bold(self):
        md = ("# N\n\n## S\n\n### Paradigm · p.6\n- Key points:\n"
              "  - Software paradigm **refers to** a **theoretical framework**.\n  - 软件范式是一个理论框架。\n"
              "- Example: OOP for a hotel system.\n- Self-test: define it.\n")
        self.assertEqual(export_notes.lint_markdown(md, blocks(md)), [])
        html = export_notes.to_html(blocks(md), "N", "C")
        self.assertIn('class="f f-pts"', html)
        self.assertIn('class="tr"', html)
        plain_md = md.replace("**", "")
        self.assertTrue(any("bold" in p for p in export_notes.lint_markdown(plain_md, blocks(plain_md))))

    def test_bilingual_notes_with_english_model_answers_count_as_english(self):
        md = ("# Software Paradigm · 冲刺笔记\n\n**怎么用**：英文是 slide 原句。\n\n### Categories · p.8\n"
              "- Keywords: development · design · programming\n"
              "  - 中文：从大到小三层\n- Self-test: name the three categories.\n\n"
              "Software Development Paradigm: Focus on the process of development (like SDLC). "
              "Includes all engineering concepts related to software development are applied.\n")
        self.assertEqual(export_notes.page_lang("Software Paradigm", blocks(md)), "en")
        self.assertEqual(export_notes.page_lang("笔记", blocks("# 笔记\n\n周转时间 = 完成时间 − 到达时间，用 FCFS 算。\n")), "zh")

    def test_word_and_reportlab_render_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "n.docx"
            doc = export_notes.Docx(notebook=True, hand_font="KaiTi", cjk=False)
            doc.build_notebook(blocks(CARD_EN), "Course")
            doc.save(out, "Notes", "Course")
            xml = zipfile.ZipFile(out).read("word/document.xml").decode()
            self.assertIn("time slice", xml)
            self.assertIn("☐ Got it", xml)
            try:
                import reportlab  # noqa: F401
            except ImportError:
                return
            pdf = Path(tmp) / "n.pdf"
            self.assertTrue(export_notes.pdf_reportlab(blocks(CARD_EN), "Notes", "Course", pdf))


class RetestPlanTest(unittest.TestCase):
    def setUp(self):
        self.tree = json.loads((ROOT / "examples" / "os-scheduling" / "knowledge-tree.json").read_text(encoding="utf-8"))

    def test_each_later_day_opens_with_a_retest(self):
        text = study_plan.plan_cram(self.tree, 6, dt.datetime(2026, 12, 18, 19, 0), 2, "en")
        self.assertIn("| Retest | 12-19 19:00", text)
        self.assertIn("| Retest | 12-20 19:00", text)
        self.assertIn("3 different days", text)

    def test_one_evening_has_no_retest_slot(self):
        text = study_plan.plan_cram(self.tree, 3, dt.datetime(2026, 12, 18, 19, 0), 0, "en")
        self.assertNotIn("| Retest |", text)


class QuizTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples" / "dsa-cram" / "questions.json").read_text(encoding="utf-8"))

    def test_examples_are_valid(self):
        for ex in ("dsa-cram", "os-scheduling"):
            data = json.loads((ROOT / "examples" / ex / "questions.json").read_text(encoding="utf-8"))
            errs, warns = quiz.validate(data)
            self.assertEqual(errs, [], ex)
            self.assertEqual(warns, [], ex)

    def test_needs_a_source_and_a_valid_answer(self):
        q = dict(self.data["questions"][0])
        q.pop("source")
        q["answer"] = 9
        errs, _ = quiz.validate({"questions": [q]})
        self.assertTrue(any("source" in e for e in errs))
        self.assertTrue(any("'answer'" in e for e in errs))

    def test_warns_on_catch_all_options_and_one_answer_position(self):
        qs = []
        for k in range(4):
            q = dict(self.data["questions"][0], id=f"x{k}", answer=0)
            qs.append(q)
        qs[0] = dict(qs[0], options=["All of the above", "b", "c", "d"])
        _, warns = quiz.validate({"questions": qs})
        self.assertTrue(any("all / none" in w for w in warns))
        self.assertTrue(any("same position" in w for w in warns))

    def test_markdown_folds_answers_and_html_embeds_safely(self):
        md = quiz.quiz_md(self.data)
        self.assertIn("<details><summary>Answer</summary>", md)
        self.assertIn("- C. 1 3 4 6 7", md)
        data = json.loads(json.dumps(self.data))
        data["questions"][0]["stem"] = "</script><script>alert(1)</script>"
        page = quiz.render_template("quiz.html", data)
        self.assertNotIn("</script><script>alert(1)", page)
        self.assertNotIn("http://", page.replace("http://www.w3.org", ""))

    def test_flashcards_need_front_back_source_and_reach_the_page_and_anki(self):
        data = {"lang": "en", "ui": "zh", "questions": [], "cards": [
            {"id": "c1", "front": "Define paradigm", "back": "A pattern, example or sample.", "source": "p.6"}]}
        self.assertEqual(quiz.validate(data)[0], [])
        bad = {"cards": [{"id": "c2", "front": "x", "back": ""}]}
        errs = quiz.validate(bad)[0]
        self.assertTrue(any("front" in e for e in errs) and any("source" in e for e in errs))
        self.assertIn("Define paradigm", quiz.anki_csv(data))
        self.assertIn("Define paradigm", quiz.quiz_md(data))

    def test_anki_csv_has_front_back_point(self):
        rows = quiz.anki_csv(self.data).strip().splitlines()
        self.assertEqual(len(rows), len(self.data["questions"]))
        self.assertIn("p5", rows[0])

    def test_cli_writes_page_markdown_and_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            rc = quiz.main([str(ROOT / "examples" / "os-scheduling" / "questions.json"), "--out", str(t / "q.html"),
                            "--md", str(t / "q.md"), "--anki", str(t / "c.csv")])
            self.assertEqual(rc, 0)
            for name in ("q.html", "q.md", "c.csv"):
                self.assertTrue((t / name).stat().st_size > 0)


if __name__ == "__main__":
    unittest.main()
