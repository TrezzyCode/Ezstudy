"""Tests for the EzStudy scripts. Standard library only.

    python -m unittest discover -s tests

The fixtures in tests/fixtures are built by make_fixtures.py and committed.
"""
import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "ezstudy" / "scripts"
FIXTURES = Path(__file__).parent / "fixtures"
EXAMPLE_TREE = ROOT / "examples" / "os-scheduling" / "knowledge-tree.json"

sys.path.insert(0, str(SCRIPTS))
import extract_slides  # noqa: E402
import knowledge_map  # noqa: E402
import priority_list  # noqa: E402
import study_plan  # noqa: E402
import datetime as dt  # noqa: E402


class ExtractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = extract_slides.extract([FIXTURES / "os-scheduling.pptx"])
        cls.pages = cls.data["files"][0]["pages"]

    def test_reads_every_slide_in_order(self):
        self.assertEqual(len(self.pages), 9)
        self.assertEqual(self.pages[0]["title"], "CPU 调度（第 5 章）")
        self.assertEqual(self.pages[3]["title"], "最短作业优先 SJF")

    def test_keeps_speaker_notes_and_exam_keywords(self):
        p2 = self.pages[1]
        self.assertIn("考试重点", p2["notes"])
        self.assertIn("重点", p2["exam_keywords"])
        self.assertIn("会考", self.pages[8]["exam_keywords"])

    def test_bold_runs_and_repeated_terms(self):
        self.assertIn("周转时间", self.pages[1]["bold"])
        terms = {t["term"] for t in self.data["repeated_terms"]}
        self.assertIn("等待时间", terms)

    def test_image_only_slide_is_reported_unread(self):
        self.assertTrue(self.pages[7]["unread"])
        self.assertFalse(self.pages[1]["unread"])

    def test_bad_inputs_do_not_stop_good_ones(self):
        with tempfile.TemporaryDirectory() as tmp:
            broken = Path(tmp) / "broken.pptx"
            broken.write_bytes(b"not a zip")
            old = Path(tmp) / "old.ppt"
            old.write_bytes(b"x")
            data = extract_slides.extract([broken, old, FIXTURES / "os-scheduling.pptx"])
        self.assertEqual(len(data["files"]), 1)
        self.assertEqual(len(data["errors"]), 2)
        self.assertTrue(all("PDF" in e["error"] for e in data["errors"]))

    def test_text_file_page_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            notes = Path(tmp) / "notes.md"
            notes.write_text("<!-- page 1 -->\nTCP\n三次握手是重点\n<!-- page 2 -->\nUDP\n无连接\n", encoding="utf-8")
            data = extract_slides.extract([notes])
        pages = data["files"][0]["pages"]
        self.assertEqual([p["title"] for p in pages], ["TCP", "UDP"])
        self.assertIn("重点", pages[0]["exam_keywords"])

    def test_pasted_page_numbers_are_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            notes = Path(tmp) / "pasted.md"
            notes.write_text("--- p.5 ---\nTCP\n握手\n--- p.7 ---\nUDP\n无连接\n", encoding="utf-8")
            pages = extract_slides.extract([notes])["files"][0]["pages"]
        self.assertEqual([(p["page"], p["title"]) for p in pages], [(5, "TCP"), (7, "UDP")])

    def test_page_signals(self):
        by_page = {p["page"]: p["signals"] for p in self.pages}
        self.assertEqual(by_page[5]["hint"], "high")          # exam words + worked example
        self.assertTrue(any("worked example" in r for r in by_page[5]["reasons"]))
        self.assertTrue(any("summary" in r for r in by_page[9]["reasons"]))
        self.assertEqual(by_page[8]["hint"], "low")           # the image-only slide

    def test_unread_image_path_is_portable_with_or_without_ocr(self):
        for text in ("", "Text recovered from a scanned page. " * 4):
            with self.subTest(ocr=bool(text)), tempfile.TemporaryDirectory() as tmp:
                data = copy.deepcopy(self.data)
                page = data["files"][0]["pages"][7]
                pdf = Path(tmp) / "lecture.pdf"
                with patch.object(extract_slides, "_to_pdf", return_value=pdf), \
                     patch.object(extract_slides, "_render_page", return_value=True), \
                     patch.object(extract_slides, "_ocr", return_value=text):
                    extract_slides.render_unread(data, {"s1": pdf}, Path(tmp))
                self.assertEqual(page["image"], "unread-pages/s1-p8.png")
                self.assertIn("Page image for visual reading: unread-pages/s1-p8.png",
                              extract_slides.to_markdown(data))
                self.assertEqual(bool(page.get("ocr")), bool(text))
                self.assertEqual(page["unread"], not text)

    @unittest.skipUnless(extract_slides.shutil.which("pdftoppm"), "pdftoppm not installed")
    def test_unread_pdf_page_is_rendered_for_visual_reading(self):
        pdf = FIXTURES / "os-scheduling.pdf"
        with tempfile.TemporaryDirectory() as tmp:
            paths = {}
            data = extract_slides.extract([pdf], paths)
            extract_slides.render_unread(data, paths, Path(tmp))
            page8 = data["files"][0]["pages"][7]
            self.assertEqual(page8["image"], "unread-pages/s1-p8.png")
            self.assertTrue((Path(tmp) / page8["image"]).stat().st_size > 1000)

    @unittest.skipUnless((FIXTURES / "os-scheduling.pdf").exists(), "PDF fixture not built")
    def test_pdf_copy_is_marked_duplicate(self):
        data = extract_slides.extract([FIXTURES / "os-scheduling.pptx", FIXTURES / "os-scheduling.pdf"])
        if len(data["files"]) < 2:
            self.skipTest("no PDF reader installed")
        pdf_pages = data["files"][1]["pages"]
        self.assertEqual(len(pdf_pages), 9)
        self.assertEqual(pdf_pages[1].get("duplicate_of"), "s1 p.2")

    def test_cli_writes_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run([sys.executable, str(SCRIPTS / "extract_slides.py"),
                                  str(FIXTURES / "os-scheduling.pptx"), "--out-dir", tmp],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("unread pages: [8]", run.stdout)
            self.assertTrue((Path(tmp) / "extracted.md").exists())


class KeywordTest(unittest.TestCase):
    def test_english_keywords_match_whole_words(self):
        hits = lambda text: [k for k in extract_slides.EXAM_KEYWORDS if extract_slides.has_keyword(k, text.lower())]  # noqa: E731
        self.assertEqual(hits("Worked example: Dijkstra"), [])
        self.assertEqual(hits("Finally, we merge"), [])
        self.assertIn("exam", hits("This table is examined every year"))
        self.assertIn("final", hits("Final exam: run Dijkstra"))
        self.assertIn("考试", hits("考试重点"))

    def test_dsa_pdf_fixture(self):
        data = extract_slides.extract([FIXTURES / "dsa-sorting-graphs.pdf"])
        pages = data["files"][0]["pages"]
        self.assertEqual(len(pages), 15)
        self.assertEqual([p["page"] for p in pages if p["exam_keywords"]], [3, 5, 6, 10, 12, 14])


class KnowledgeMapTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree = json.loads(EXAMPLE_TREE.read_text(encoding="utf-8"))
        cls.extraction = extract_slides.extract([FIXTURES / "os-scheduling.pptx"])

    def check(self, tree):
        return knowledge_map.validate(tree, self.extraction)

    def test_example_tree_is_valid(self):
        errors, warnings = self.check(self.tree)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_missing_page_is_an_error(self):
        tree = copy.deepcopy(self.tree)
        tree["chapters"][0]["topics"][0]["points"][0]["sources"][0]["pages"] = [42]
        errors, _ = self.check(tree)
        self.assertTrue(any("p.42 does not exist" in e for e in errors))

    def test_unread_page_is_a_warning(self):
        tree = copy.deepcopy(self.tree)
        tree["chapters"][0]["topics"][0]["points"][0]["sources"][0]["pages"] = [8]
        _, warnings = self.check(tree)
        self.assertTrue(any("could not be read" in w for w in warnings))

    def test_point_without_source_must_be_supplement(self):
        tree = copy.deepcopy(self.tree)
        del tree["chapters"][0]["topics"][0]["points"][0]["sources"]
        errors, _ = self.check(tree)
        self.assertTrue(any("no sources" in e for e in errors))

    def test_cycle_and_unknown_dependency(self):
        tree = copy.deepcopy(self.tree)
        pts = tree["chapters"][0]["topics"][0]["points"]
        pts[0]["depends_on"] = ["p2"]          # p2 already depends on p1
        pts[2]["depends_on"] = ["nope"]
        errors, _ = self.check(tree)
        self.assertTrue(any("cycle" in e for e in errors))
        self.assertTrue(any("unknown point 'nope'" in e for e in errors))

    def test_bad_enum(self):
        tree = copy.deepcopy(self.tree)
        tree["chapters"][0]["topics"][0]["points"][0]["importance"] = "critical"
        errors, _ = self.check(tree)
        self.assertTrue(any("importance must be" in e for e in errors))

    def test_mermaid_uses_containment_and_safe_labels(self):
        tree = copy.deepcopy(self.tree)
        tree["chapters"][0]["topics"][0]["points"][0]["title"] = 'A "quoted" <b>title</b>'
        text = knowledge_map.render_mermaid(tree)[0][1]
        self.assertTrue(text.startswith("flowchart LR"))
        self.assertIn("subgraph n_t1", text)
        self.assertIn("#quot;quoted#quot;", text)
        self.assertNotIn("<b>", text)
        self.assertIn("n_p1 --> n_p2", text)
        self.assertIn("class n_p10 supp", text)

    def test_large_tree_is_split(self):
        tree = copy.deepcopy(self.tree)
        base = tree["chapters"][0]
        for i in range(2, 5):
            ch = copy.deepcopy(base)
            ch["id"] = f"c{i}"
            for t in ch["topics"]:
                t["id"] = f"{t['id']}_{i}"
                for p in t["points"]:
                    p["id"] = f"{p['id']}_{i}"
                    p["depends_on"] = [f"{d}_{i}" for d in p.get("depends_on", [])]
            tree["chapters"].append(ch)
        self.assertEqual(self.check(tree)[0], [])
        outputs = knowledge_map.render_mermaid(tree)
        self.assertEqual([s for s, _ in outputs],
                         ["knowledge-map", "knowledge-map-ch1", "knowledge-map-ch2",
                          "knowledge-map-ch3", "knowledge-map-ch4"])

    def test_html_is_self_contained_and_escaped(self):
        tree = copy.deepcopy(self.tree)
        tree["course"] = "</script><script>alert(1)</script>"
        html = knowledge_map.render_html(tree, self.extraction)
        self.assertNotIn("/*EZSTUDY_DATA*/", html)
        self.assertEqual(html.count("</script>"), 2)  # the data block and the code block only
        self.assertNotIn("http://", html.replace("http://www.w3.org", ""))
        self.assertNotIn("https://", html)

    def test_cli_refuses_invalid_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"course": "x", "chapters": [{"id": "c1", "title": "c"}]}))
            run = subprocess.run([sys.executable, str(SCRIPTS / "knowledge_map.py"), str(bad),
                                  "--out-dir", tmp], capture_output=True, text=True)
            self.assertEqual(run.returncode, 1)
            self.assertFalse((Path(tmp) / "knowledge-map.html").exists())


class PriorityListTest(unittest.TestCase):
    def setUp(self):
        self.tree = json.loads(EXAMPLE_TREE.read_text(encoding="utf-8"))
        self.past = extract_slides.extract([FIXTURES / "os-past-paper.md"])

    def test_groups_and_cram_order(self):
        text = priority_list.render(copy.deepcopy(self.tree), None)
        explicit = text.index("## 材料明确要求")
        inferred = text.index("## 推断可能考")
        supp = text.index("## 材料之外的补充")
        self.assertLess(explicit, inferred)
        self.assertLess(inferred, supp)
        # high + easy before high + medium difficulty within a group
        self.assertLess(text.index("| 周转时间 |"), text.index("| 调度算法对比 |"))
        self.assertIn("不保证押中考点", text)
        self.assertNotIn("往年题带来的变化", text)

    def test_past_papers_promote_and_report(self):
        tree = copy.deepcopy(self.tree)
        changes = priority_list.apply_past_papers(tree, self.past, "zh")
        changed = {title: kind for title, (kind, _, _) in changes}
        self.assertEqual(changed["RR 时间片轮转"], "promoted")
        self.assertEqual(changed["SJF 最短作业优先"], "confirmed")
        self.assertNotIn("优先级调度与老化", changed)
        points = {p["id"]: p for p in priority_list._points(tree)}
        self.assertEqual(points["p6"]["importance"], "high")
        self.assertEqual(points["p6"]["exam_signal"], "explicit")
        self.assertIn("往年题 os-past-paper.md p.1", points["p6"]["importance_basis"])
        self.assertTrue(points["p10"]["supplement"])          # still a supplement
        text = priority_list.render(tree, changes)
        self.assertIn("**RR 时间片轮转**：中 → 高", text)

    def test_english_labels(self):
        tree = copy.deepcopy(self.tree)
        tree["language"] = "en"
        text = priority_list.render(tree, [])
        self.assertIn("## Stated in the material", text)
        self.assertIn("Past papers did not change the order.", text)

    def test_bad_question_type_is_rejected(self):
        tree = copy.deepcopy(self.tree)
        tree["chapters"][0]["topics"][0]["points"][0]["question_types"] = ["essay"]
        errors, _ = knowledge_map.validate(tree, None)
        self.assertTrue(any("question_types" in e for e in errors))


class StudyPlanTest(unittest.TestCase):
    def setUp(self):
        self.tree = json.loads(EXAMPLE_TREE.read_text(encoding="utf-8"))
        self.start = dt.datetime(2026, 12, 18, 19, 0)

    def test_cram_fits_hours_and_keeps_mock_and_review(self):
        text = study_plan.plan_cram(self.tree, 4, self.start, 0, "zh")
        self.assertIn("限时模拟测试", text)
        self.assertIn("最后复盘", text)
        # nothing is scheduled after start + 4 hours
        times = re.findall(r"12-18 \d\d:\d\d–(\d\d):(\d\d)", text)
        last = max(int(h) * 60 + int(m) for h, m in times)
        self.assertLessEqual(last, 23 * 60)

    def test_cram_never_drops_high_for_medium(self):
        for hours in (1, 2, 3, 4):
            text = study_plan.plan_cram(self.tree, hours, self.start, 0, "zh")
            dropped = text.split("这次放弃", 1)[1] if "这次放弃" in text else ""
            high = [p["title"] for p in study_plan.points_of(self.tree) if p["importance"] == "high"]
            medium = [p["title"] for p in study_plan.points_of(self.tree) if p["importance"] == "medium"]
            if any(h in dropped for h in high):
                table = text.split("这次放弃")[0]
                self.assertFalse(any(f"{m} p." in table for m in medium), hours)

    def test_cram_order_high_easy_first(self):
        text = study_plan.plan_cram(self.tree, 10, self.start, 0, "zh")
        self.assertLess(text.index("周转时间 p.2"), text.index("SJF 最短作业优先 p.4"))

    def test_cram_per_day_limit_moves_to_next_day(self):
        text = study_plan.plan_cram(self.tree, 10, self.start, 2, "zh")
        self.assertIn("12-19", text)

    def test_cram_per_day_fits_the_days_the_hours_cover(self):
        # 6 h at 2 h/day covers 3 days; fragmented blocks used to push the final
        # review onto a 4th day (eval os-pastpaper-3d, finding F7).
        tree = json.loads(json.dumps(self.tree))
        for p in study_plan.points_of(tree):
            if p["id"] in ("p4", "p6", "p10"):
                p["importance"] = "high"
        text = study_plan.plan_cram(tree, 6, self.start, 2, "zh")
        days = set(re.findall(r"\| (12-\d\d) \d\d:\d\d–", text))
        self.assertEqual(days, {"12-18", "12-19", "12-20"})
        self.assertIn("最后复盘", text)

    def test_cram_per_day_does_not_overfill_early_days(self):
        text = study_plan.plan_cram(self.tree, 6, self.start, 2, "zh")
        first_day = re.findall(r"\| 12-18 (\d\d):(\d\d)–(\d\d):(\d\d)", text)
        end = max(int(c) * 60 + int(d) for _, _, c, d in first_day)
        self.assertLessEqual(end, 21 * 60)

    def test_cram_names_missing_prerequisites(self):
        text = study_plan.plan_cram(self.tree, 2, self.start, 0, "zh")
        self.assertIn("先扫一眼前置", text)
        dropped = text.split("这次放弃", 1)[1].split("\n", 1)[0] if "这次放弃" in text else ""
        skim = re.findall(r"先扫一眼前置：([^|]+)", text)
        for item in "、".join(skim).split("、"):
            self.assertNotIn(item.split(" p.")[0].strip(), dropped)

    def test_long_route_breaks_ties_by_course_order(self):
        points = study_plan.points_of(self.tree)
        ids = [p["id"] for p in study_plan.topo_order(points, course_order=True)]
        self.assertEqual(ids, [p["id"] for p in points])

    def test_english_cram_uses_english_punctuation(self):
        text = study_plan.plan_cram(self.tree, 3, self.start, 2, "en")
        table_and_notes = text.split("```mermaid", 1)[0]
        for ch in "：、；":  # titles come from a Chinese tree and may hold （）
            self.assertNotIn(ch, table_and_notes)

    def test_quick_path_includes_prerequisites_in_order(self):
        text = study_plan.plan_quick(self.tree, ["p8"], "zh")
        for title in ("周转时间", "等待时间", "SJF 最短作业优先", "FCFS 先来先服务"):
            self.assertIn(title, text)
        self.assertNotIn("RR 时间片轮转", text)
        self.assertLess(text.index("| 1 | 周转时间"), text.index("等待时间 p.2"))
        self.assertIn("s2 --> s5", text)

    def test_long_reviews_before_exam(self):
        text = study_plan.plan_long(self.tree, 4, 1, dt.date(2026, 12, 21), "zh")
        self.assertIn("机动周", text)
        self.assertIn("考前总复习**: 01-17", text)
        reviews = re.findall(r"第 \d 周 ↺ :t\d+, (\d{4}-\d\d-\d\d)", text)
        self.assertTrue(reviews)
        self.assertTrue(all(r < "2027-01-17" for r in reviews))

    def test_review_offsets_expand_and_are_capped(self):
        self.assertEqual(study_plan.review_offsets(60), [1, 4, 11, 23])
        self.assertTrue(all(b - a <= 2 for a, b in zip([0] + study_plan.review_offsets(10),
                                                         study_plan.review_offsets(10))))

    def test_cli_rejects_bad_hours(self):
        run = subprocess.run([sys.executable, str(SCRIPTS / "study_plan.py"), "cram", str(EXAMPLE_TREE),
                              "--hours", "0"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 1)


if __name__ == "__main__":
    unittest.main()
