"""Tests for the EzStudy scripts. Standard library only.

    python -m unittest discover -s tests

The fixtures in tests/fixtures are built by make_fixtures.py and committed.
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "ezstudy" / "scripts"
FIXTURES = Path(__file__).parent / "fixtures"
EXAMPLE_TREE = ROOT / "examples" / "os-scheduling" / "knowledge-tree.json"

sys.path.insert(0, str(SCRIPTS))
import extract_slides  # noqa: E402
import knowledge_map  # noqa: E402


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


if __name__ == "__main__":
    unittest.main()
