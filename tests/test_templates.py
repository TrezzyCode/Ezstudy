"""Tests for the Stage 5 visual templates and the PDF/Word export. Standard library only.

    python -m unittest discover -s tests
"""
import io
import json
import re
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from xml.dom import minidom

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "ezstudy" / "scripts"
TEMPLATES = ROOT / "skills" / "ezstudy" / "assets" / "templates"
EXAMPLES = ROOT / "examples"
sys.path.insert(0, str(SCRIPTS))
import _common  # noqa: E402
import algo_steps  # noqa: E402
import code_trace  # noqa: E402
import export_notes  # noqa: E402
import study_sheets  # noqa: E402


def quiet(fn, *a, **kw):
    with redirect_stdout(io.StringIO()) as buf:
        result = fn(*a, **kw)
    return result, buf.getvalue()


def algo(argv):
    return algo_steps.build(algo_steps.make_parser().parse_args(argv + ["--lang", "en"]))


class CommonTest(unittest.TestCase):
    def test_embedded_json_cannot_close_the_script_element(self):
        blob = _common.embed_json({"x": "</script><script>alert(1)</script> & <!--"})
        self.assertNotIn("<", blob)
        self.assertNotIn(">", blob)
        self.assertEqual(json.loads(blob)["x"], "</script><script>alert(1)</script> & <!--")

    def test_every_template_has_both_placeholders(self):
        for name in ("algo-steps.html", "code-trace.html", "compare.html", "cheatsheet.html",
                     "complexity.html"):
            text = (TEMPLATES / name).read_text(encoding="utf-8")
            self.assertIn("/*EZSTUDY_BASE_CSS*/", text, name)
            self.assertIn("/*EZSTUDY_DATA*/", text, name)
            self.assertNotIn("innerHTML", text, f"{name}: render with textContent")
            self.assertNotRegex(text, r"\son[a-z]+=", f"{name}: use addEventListener")
            self.assertNotRegex(text, r"(src|href)=[\"']https?://", f"{name}: no network requests")

    def test_complexity_chart_is_printable_and_self_contained(self):
        html = _common.render_template("complexity.html", {"N": 32})
        self.assertNotIn("/*EZSTUDY_", html)
        self.assertIn('{"N": 32}', html)
        self.assertNotRegex(html, r"<link|<script[^>]+src=|@import|fetch\(")
        self.assertRegex(html, r"@page\s*\{[^}]*size:\s*A4")
        self.assertIn("@media print", html)
        for label in ("O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n²)"):
            self.assertIn(label, html)
        self.assertIn("Math.log2(n)", html)
        self.assertIn("n * n", html)


class AlgoStepsTest(unittest.TestCase):
    def test_sorts_end_sorted_with_every_algorithm(self):
        data = [3, 7, 8, 5, 2, 1, 9, 5, 4]
        for name in ("bubble", "selection", "insertion", "quick", "merge"):
            page = algo([name, "--data", ",".join(map(str, data))])
            self.assertEqual(page["steps"][-1]["array"], sorted(data), name)
            self.assertEqual(page["steps"][0]["array"], data, name)

    def test_bubble_stops_early_on_sorted_input(self):
        page = algo(["bubble", "--data", "1,2,3,4"])
        self.assertTrue(any("stop early" in s["caption"] for s in page["steps"]))
        self.assertLessEqual(len(page["steps"]), 7)

    def test_binary_search_finds_and_misses(self):
        hit = algo(["binary-search", "--data", "1,3,5,7,9,11", "--target", "9"])
        self.assertEqual(hit["steps"][-1]["found"], [4])
        miss = algo(["binary-search", "--data", "1,3,5,7,9,11", "--target", "4"])
        self.assertIn("not present", miss["steps"][-1]["caption"])
        with self.assertRaises(SystemExit):
            algo(["binary-search", "--data", "3,1,2", "--target", "1"])

    def test_bfs_and_dfs_orders(self):
        g = "A-B,A-C,B-D,C-D,D-E"
        self.assertEqual(algo(["bfs", "--graph", g, "--start", "A"])["steps"][-1]["visited"], list("ABCDE"))
        self.assertEqual(algo(["dfs", "--graph", g, "--start", "A"])["steps"][-1]["visited"], list("ABDCE"))

    def test_directed_bfs_only_follows_edge_direction(self):
        page = algo(["bfs", "--graph", "A-B,C-A", "--start", "A", "--directed"])
        self.assertEqual(page["steps"][-1]["visited"], ["A", "B"])

    def test_dijkstra_distances(self):
        page = algo(["dijkstra", "--graph", "A-B:4,A-C:1,C-B:2,B-D:1,C-D:5,D-E:3", "--start", "A"])
        self.assertEqual(page["steps"][-1]["labels"], {"A": "0", "B": "3", "C": "1", "D": "4", "E": "7"})
        with self.assertRaises(SystemExit):
            algo(["dijkstra", "--graph", "A-B:-1"])

    def test_dijkstra_marks_unreachable_vertices(self):
        page = algo(["dijkstra", "--graph", "A-B:2,C", "--start", "A"])
        self.assertEqual(page["steps"][-1]["labels"]["C"], "∞")

    def test_lcs_matches_the_textbook_example(self):
        page = algo(["lcs", "--a", "ABCBDAB", "--b", "BDCABA"])
        self.assertIn('"BCBA"', page["steps"][-1]["caption"])
        self.assertEqual(page["steps"][-1]["cells"][7][6], 4)

    def test_knapsack_optimum_and_choice(self):
        page = algo(["knapsack", "--weights", "1,3,4,5", "--values", "1,4,5,7", "--capacity", "7"])
        self.assertEqual(page["steps"][-1]["cells"][4][7], 9)
        self.assertIn("2, 3", page["steps"][-1]["caption"])

    def test_step_lines_point_into_the_pseudocode(self):
        for argv in (["quick", "--data", "5,1,4"], ["dijkstra", "--graph", "A-B:1,B-C:2"], ["lcs", "--a", "AB", "--b", "BA"]):
            page = algo(argv)
            for s in page["steps"]:
                if s["line"] is not None:
                    self.assertTrue(1 <= s["line"] <= len(page["pseudocode"]), argv)

    def test_custom_steps_are_validated(self):
        good = {"kind": "array", "pseudocode": ["a", "b"], "steps": [{"array": [1, 2], "caption": "start", "line": 2}]}
        self.assertEqual(algo_steps.validate_custom(good), [])
        bad = {"kind": "array", "pseudocode": ["a"], "steps": [{"array": [1], "caption": "x", "line": 5}, {"caption": "y"}]}
        errs = algo_steps.validate_custom(bad)
        self.assertTrue(any("line 5" in e for e in errs))
        self.assertTrue(any("needs 'array'" in e for e in errs))
        graph = {"kind": "graph", "nodes": ["A"], "edges": [["A", "Z", None]], "steps": [{"visited": [], "caption": "c"}]}
        self.assertTrue(any("unknown vertex" in e for e in algo_steps.validate_custom(graph)))

    def test_reference_doc_custom_example_is_valid(self):
        doc = (ROOT / "skills/ezstudy/references/visual-templates.md").read_text(encoding="utf-8")
        blob = re.search(r'```json\n(\{"kind": "array".*?)\n```', doc, re.S).group(1)
        self.assertEqual(algo_steps.validate_custom(json.loads(blob)), [])

    def test_html_page_and_markdown(self):
        page = algo(["insertion", "--data", "4,3"])
        html = _common.render_template("algo-steps.html", page)
        self.assertIn('"array"', html)
        self.assertNotIn("/*EZSTUDY", html)
        md = algo_steps.to_markdown(page)
        self.assertIn("| 0 | 4 3 |", md)


class CodeTraceTest(unittest.TestCase):
    SRC = "def fact(n):\n    if n <= 1:\n        return 1\n    rest = fact(n - 1)\n    return n * rest"

    def test_recursion_reads_in_execution_order(self):
        trace = code_trace.run_trace(self.SRC, "print(fact(3))")
        rows = trace["rows"]
        self.assertIsNone(trace["error"])
        returns = [r["ret"] for r in rows if "ret" in r]
        self.assertEqual(returns, ["1", "2", "6"])
        calls = [r["calls"] for r in rows if "calls" in r]
        self.assertEqual(calls, ["fact(n=3)", "fact(n=2)", "fact(n=1)"])
        resumed = [r for r in rows if r.get("resume")]
        self.assertEqual([r["changes"].get("rest") for r in resumed[:2]], ["1", "2"])
        self.assertEqual(rows[-1]["out"], "6\n")
        self.assertEqual(max(r["depth"] for r in rows), 3)

    def test_errors_and_endless_loops_are_reported_not_hung(self):
        err = code_trace.run_trace("x = [1]\ny = x[3]", None)
        self.assertIn("IndexError", err["error"])
        loop = code_trace.run_trace("while True:\n    pass", None)
        self.assertTrue(loop["truncated"])
        self.assertEqual(len(loop["rows"]), code_trace.MAX_ROWS)

    def test_traced_code_cannot_see_the_tracer(self):
        trace = code_trace.run_trace("import sys\nprint(sys.gettrace() is None)", None)
        self.assertEqual(trace["rows"][-1].get("out"), "False\n")      # traced, and runs in its own process

    def test_hand_written_rows_are_validated(self):
        data = {"code": "int a = 1;\na++;", "rows": [{"line": 1, "changes": {"a": "1"}}, {"line": 9}]}
        errs = code_trace.validate_rows(data)
        self.assertEqual(len(errs), 1)
        self.assertIn("line 9", errs[0])

    def test_markdown_marks_calls_and_continuations(self):
        trace = code_trace.run_trace(self.SRC, "fact(2)")
        page = code_trace.build_page(self.SRC + "\nfact(2)", trace, "zh", "t", None, "python")
        md = code_trace.to_markdown(page)
        self.assertIn("调用 fact(n=2)", md)
        self.assertIn("（续）", md)
        self.assertIn("返回 2", md)


class StudySheetsTest(unittest.TestCase):
    def test_example_compare_is_valid_and_cites_every_row(self):
        data = json.loads((EXAMPLES / "os-scheduling/visuals/compare.json").read_text(encoding="utf-8"))
        self.assertEqual(study_sheets.validate_compare(data), [])
        md = study_sheets.compare_md(data)
        for line in md.splitlines()[4:10]:
            self.assertRegex(line, r"p\.\d")

    def test_compare_requires_sources_and_matching_columns(self):
        data = {"items": ["A", "B"], "rows": [{"aspect": "x", "values": ["1"]}]}
        errs = study_sheets.validate_compare(data)
        self.assertTrue(any("2 entries" in e for e in errs))
        self.assertTrue(any("source" in e for e in errs))
        data["rows"][0].update(values=["1", "2"], supplement=True)
        self.assertEqual(study_sheets.validate_compare(data), [])
        self.assertIn("补充·待核实", study_sheets.compare_md(data))

    def test_cheatsheet_draft_from_tree_keeps_levels_and_citations(self):
        tree = json.loads((EXAMPLES / "os-scheduling/knowledge-tree.json").read_text(encoding="utf-8"))
        sheet = study_sheets.cheatsheet_from_tree(tree, {"high"})
        items = [it for s in sheet["sections"] for it in s["items"]]
        self.assertTrue(items)
        self.assertTrue(all(it["level"] == "high" for it in items))
        self.assertTrue(all(it.get("source") or it.get("supplement") for it in items))
        self.assertEqual(study_sheets.validate_cheatsheet(sheet), [])

    def test_cheatsheet_warns_when_too_long(self):
        sheet = {"lang": "zh", "sections": [{"heading": "h", "items": [{"term": "t", "text": "字" * 3000, "source": "p.1"}]}]}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "s.json"
            path.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
            code, out = quiet(study_sheets.main, ["cheatsheet", str(path)])
        self.assertEqual(code, 0)
        self.assertIn("WARNING", out)

    def test_cheatsheet_rejects_items_without_source(self):
        sheet = {"sections": [{"heading": "h", "items": [{"term": "t"}]}]}
        self.assertTrue(study_sheets.validate_cheatsheet(sheet))


class ExportTest(unittest.TestCase):
    MD = """# 标题

> 引用 **粗体**

正文 `code_x` 和 *斜体*，补充·待核实，链接 [x](https://example.org)。

- 一
  - 二
1. A
2. B

| a | b |
|---|---|
| 1 | 2 \\| 3 |

<details><summary>答案</summary>

答案正文

</details>

```python
x = 1 < 2
```

```mermaid
flowchart LR
  A --> B
```
"""

    def blocks(self):
        return export_notes.parse_markdown(self.MD, Path("."))

    def test_markdown_blocks(self):
        kinds = [b[0] for b in self.blocks()]
        self.assertEqual(kinds, ["h", "quote", "p", "ul", "ol", "table", "p", "p", "code", "mermaid"])
        table = self.blocks()[5]
        self.assertEqual(export_notes.plain(table[2][0][1]), "2 | 3")
        ul = self.blocks()[3]
        self.assertEqual([lv for lv, _, _ in ul[1]], [0, 1])
        self.assertEqual(export_notes.plain(self.blocks()[6][1]), "答案")

    def test_inline_styles_do_not_break_snake_case(self):
        runs = export_notes.parse_inline("a snake_case_name and **b** _i_")
        self.assertEqual(runs[0], ("a snake_case_name and ", frozenset(), None))
        self.assertIn(("b", frozenset({"b"}), None), runs)
        self.assertIn(("i", frozenset({"i"}), None), runs)

    def test_html_escapes_and_marks_supplements(self):
        html = export_notes.to_html(self.blocks(), "t<", "course")
        self.assertIn("x = 1 &lt; 2", html)
        self.assertIn('<span class="supp">补充·待核实</span>', html)
        self.assertIn("<title>t&lt;</title>", html)

    def test_unsafe_links_are_not_linked(self):
        html = export_notes.runs_html(export_notes.parse_inline("[x](javascript:alert(1))"))
        self.assertNotIn("href", html)

    def test_docx_is_a_valid_package(self):
        blocks, _ = export_notes.render_mermaid(self.blocks(), Path(tempfile.mkdtemp()))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "n.docx"
            doc = export_notes.Docx()
            doc.build(blocks)
            doc.save(out, "标题", "课程")
            with zipfile.ZipFile(out) as z:
                names = z.namelist()
                for name in names:
                    if name.endswith(".xml") or name.endswith(".rels"):
                        minidom.parseString(z.read(name))          # well-formed
                body = z.read("word/document.xml").decode()
                rels = z.read("word/_rels/document.xml.rels").decode()
        self.assertIn("word/footer1.xml", names)
        self.assertIn("补充·待核实", body)
        self.assertIn('w:fill="FFF6DC"', body)
        self.assertIn("https://example.org", rels)
        self.assertEqual(body.count('<w:pStyle w:val="Title"/>'), 1)

    def test_pdf_with_any_available_engine(self):
        with tempfile.TemporaryDirectory() as tmp:
            notes = Path(tmp) / "n.md"
            notes.write_text(self.MD, encoding="utf-8")
            pdf = Path(tmp) / "n.pdf"
            code, out = quiet(export_notes.main, [str(notes), "--pdf", str(pdf)])
            if code != 0:
                self.assertIn("no PDF engine", out)
                self.skipTest("no PDF engine in this environment")
            self.assertTrue(pdf.read_bytes().startswith(b"%PDF"))


class ExportLayoutTest(unittest.TestCase):
    """Rules that keep exported pages readable (overlap, squashed columns, split headings)."""

    def runs(self, *cells):
        return [export_notes.parse_inline(c) for c in cells]

    def test_short_columns_stay_narrow_and_words_fit(self):
        head = self.runs("算法", "最好", "稳定", "备注")
        rows = [self.runs("Quicksort (Lomuto partition, last element pivot)", "O(n log n)", "No",
                          "已排序输入 + 最后一个元素做主元时退化 p.5")]
        w = export_notes.col_weights(head, rows)
        self.assertAlmostEqual(sum(w), 1.0)
        self.assertLess(w[2], w[0])
        # "O(n log n)" (10 chars + padding) fits whole in an 88-character line
        self.assertGreaterEqual(w[1] * 88, 12)

    def test_lint_flags_layout_problems(self):
        md = "# T\n\n# Second title\n\n| a | b | c | d | e | f | g |\n|---|---|---|---|---|---|---|\n" \
             "| 1 | 2 | 3 | 4 | 5 | 6 | 7 |\n\n```\n" + "x" * 100 + "\n```\n\n<div>raw</div>\n\n" \
             "要不要导出成 PDF 或 Word？\n"
        blocks = export_notes.parse_markdown(md, Path("."))
        text = " | ".join(export_notes.lint_markdown(md, blocks))
        for expected in ("7 columns", "100-character line", "2 top-level", "raw HTML <div>", "export question"):
            self.assertIn(expected, text)

    def test_lint_warns_only_when_a_citation_leaves_an_empty_card_heading(self):
        for heading in ("p.4", "**p.4**", "p.4–6"):
            with self.subTest(heading=heading):
                md = f"# Notes\n\n## Scheduling\n\n### {heading}\n\nExample.\n"
                warnings = export_notes.lint_markdown(md, export_notes.parse_markdown(md, Path(".")))
                self.assertEqual(len(warnings), 1)
                self.assertIn("card title", warnings[0])
                self.assertIn("p.4", warnings[0])
        md = "# Notes\n\n## Scheduling\n\n### Turnaround time · p.4\n\nExample.\n"
        self.assertEqual(export_notes.lint_markdown(md, export_notes.parse_markdown(md, Path("."))), [])

    def test_clean_notes_pass_lint(self):
        md = "# T\n\n## A\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n<details>\n<summary>Answers</summary>\n\n- x\n\n</details>\n"
        self.assertEqual(export_notes.lint_markdown(md, export_notes.parse_markdown(md, Path("."))), [])

    def test_headings_and_labels_keep_with_next(self):
        blocks = export_notes.parse_markdown("# T\n\n**答案**\n\n- a\n", Path("."))
        html = export_notes.to_html(blocks, "T", "c", "plain")
        self.assertIn('<p class="label">', html)
        self.assertIn("break-inside: avoid", export_notes.to_html(blocks, "T", "c"))
        self.assertIn("break-inside: avoid", html)
        self.assertTrue(export_notes.is_label(export_notes.parse_inline("自测：")))
        self.assertFalse(export_notes.is_label(export_notes.parse_inline("A normal sentence.")))

    def test_docx_table_widths_follow_content(self):
        doc = export_notes.Docx()
        doc.table(self.runs("Point", "Yes?"), [self.runs("A long explanation of the point in words", "Yes")])
        widths = [int(x) for x in re.findall(r'gridCol w:w="(\d+)"', doc.body[0])]
        self.assertGreater(widths[0], widths[1])
        self.assertIn('tblLayout w:type="fixed"', doc.body[0])



NOTEBOOK_MD = """# 操作系统 · 临考笔记

## 时间块 1

**周转时间** · p.2

- 记法：**周转 = 完成 − 到达**

### 等待时间 · p.2-3

- 易错：只算第一次等待

**这是一句很长的普通句子，开头加粗但不是卡片标题**，后面还有很多很多很多很多很多很多解释文字。

**自测**：（答案在下方）

1. 算平均等待时间

## 时间块 2

**甘特图画法** · 补充·待核实（课件没有讲）

- 记法：先画甘特图
"""


class NotebookStyleTest(unittest.TestCase):
    """The default "notebook" look: a section per ##, numbered cards with page chips."""

    def setUp(self):
        self.blocks = export_notes.parse_markdown(NOTEBOOK_MD, Path("."))

    def test_layout_groups_sections_and_cards(self):
        items = export_notes.notebook_layout(self.blocks)
        kinds = [i[0] for i in items]
        self.assertEqual(kinds[:3], ["cover", "sec", "box"])
        boxes = [i for i in items if i[0] == "box"]
        self.assertEqual([(b[1], b[2], b[4]) for b in boxes],
                         [("card", 1, "p.2"), ("card", 2, "p.2-3"), ("test", None, ""), ("card", 1, "补充·待核实")])
        self.assertEqual(export_notes.plain(boxes[0][3]).strip(), "周转时间")
        # the long bold-led sentence is card content, not a new card
        self.assertTrue(any(b[0] == "p" for b in boxes[1][5]))
        title, page = export_notes.card_head(export_notes.parse_markdown("**周转时间**：完成 − 到达\n", Path("."))[0]) or (None, None)
        self.assertIsNone(title)                                         # a definition line stays a line
        self.assertTrue([i for i in items if i[0] == "sec"][0][2])        # first section: no page break

    def test_html_has_sections_cards_and_chips(self):
        html = export_notes.to_html(self.blocks, "T", "c")
        self.assertEqual(html.count('class="sec'), 2)
        self.assertIn('class="sec first"', html)
        self.assertIn('<span class="dot">2</span>', html)
        self.assertIn('<span class="chip">p.2-3</span>', html)
        self.assertIn('class="box test"', html)
        self.assertIn("LXGW WenKai", html)
        self.assertNotIn("http", html.split("<body>")[0].replace("http://www.w3.org/2000/svg", ""))  # nothing fetched

    def test_font_file_is_embedded_not_fetched(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "hand.ttf"
            f.write_bytes(b"\0\1\0\0fake")
            html = export_notes.to_html(self.blocks, "T", "c", "notebook", f)
        self.assertIn("font-family: 'EzStudy Hand'; src: url(data:font/truetype;base64,", html)

    def test_docx_notebook(self):
        doc = export_notes.Docx(notebook=True, hand_font="LXGW WenKai")
        doc.build_notebook(self.blocks, "c")
        body = "".join(doc.body)
        self.assertEqual(body.count("<w:pageBreakBefore/>"), 1)            # second section only
        self.assertEqual(body.count("<w:cantSplit/>"), 4)                 # four cards
        self.assertIn('w:val="dashed"', "".join(self._card_xml("例题 1")))   # example box
        self.assertIn('<w:u w:val="thick"', body)                         # highlighter under key words
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "n.docx"
            doc.save(out, "T", "c")
            with zipfile.ZipFile(out) as z:
                self.assertIn('<w:background w:color="FBF6EE"/>', z.read("word/document.xml").decode())
                self.assertIn('w:eastAsia="LXGW WenKai"', z.read("word/styles.xml").decode())
                self.assertIn("<w:displayBackgroundShape/>", z.read("word/settings.xml").decode())

    def _card_xml(self, title):
        doc = export_notes.Docx(notebook=True, hand_font="KaiTi")
        doc.build_notebook(export_notes.parse_markdown(f"# T\n\n**{title}**\n\n- x\n", Path(".")), "c")
        return doc.body

    def test_lint_asks_for_cards(self):
        md = "# T\n\n## A\n\nOne.\n\nTwo.\n\nThree.\n\n## B\n\n### Point · p.1\n\nOne.\n\nTwo.\n\nThree.\n"
        text = " | ".join(export_notes.lint_markdown(md, export_notes.parse_markdown(md, Path("."))))
        self.assertIn("section 'A'", text)
        self.assertNotIn("section 'B'", text)

    def test_plain_docx_unchanged(self):
        doc = export_notes.Docx()
        doc.build(self.blocks)
        self.assertNotIn("<w:pageBreakBefore/>", "".join(doc.body))
        self.assertIs(export_notes.styles_xml(None), export_notes.STYLES)

    def test_reportlab_notebook(self):
        try:
            import reportlab  # noqa: F401
        except ImportError:
            self.skipTest("reportlab not installed")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "n.pdf"
            self.assertTrue(export_notes.pdf_reportlab(self.blocks, "T", "c", out))
            self.assertGreater(out.stat().st_size, 1000)



class PackageTest(unittest.TestCase):
    """The release zip: one ezstudy/ folder, SKILL.md at its root, no caches, reproducible."""

    def test_zip_layout_and_reproducible(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import package_skill
        with tempfile.TemporaryDirectory() as tmp:
            a = package_skill.build(package_skill.SKILL, Path(tmp) / "a")
            b = package_skill.build(package_skill.SKILL, Path(tmp) / "b")
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with zipfile.ZipFile(a) as z:
                names = z.namelist()
        self.assertIn("ezstudy/SKILL.md", names)
        self.assertTrue(all(n.startswith("ezstudy/") for n in names))
        self.assertFalse([n for n in names if "__pycache__" in n or n.endswith(".pyc")])

    def test_plugin_manifest_matches_skill(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        skill_md = (ROOT / "skills" / "ezstudy" / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(plugin["name"], market["plugins"][0]["name"])
        self.assertIn(f'version: "{plugin["version"]}"', skill_md)


if __name__ == "__main__":
    unittest.main()
