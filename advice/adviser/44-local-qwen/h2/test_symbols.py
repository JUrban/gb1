import unittest
from symbols import compare, tokens


class Symbols(unittest.TestCase):
    def test_presentation(self):
        self.assertEqual(tokens(r"\left( A \, \to \Phi \right)"), tokens("(A → Φ)"))
        self.assertEqual(tokens(r"\bar{A}\quad\vee B"), tokens(r"\overline{A} \lor B"))
        self.assertNotEqual(tokens(r"\Phi A"), tokens(r"\PhiA"))

    def test_diplomatic(self):
        for a, b in ((r"\overline{AB}", r"\overline{A}B"), (r"\bar{A}", "A"),
                     ("(A)", "(A))"), ("(X)", "(x)"), ("x^2", "x_2"),
                     ("A+B", "B+A"), (r"\{A\}", "{A}"), (r"\cancel{A}", "A"),
                     (r"\seq", r"\Rightarrow"), (r"\alpha", r"\Alpha")):
            self.assertEqual(compare([a], [b])["exact"], 0)
            self.assertGreater(compare([a], [b])["edits"], 0)

    def test_order_and_coverage(self):
        self.assertEqual(compare(["A", "B"], ["B", "A"])["exact"], 1)
        self.assertEqual(compare(["A", "A"], ["A"])["missing"], 1)
        self.assertEqual(compare(["A"], ["A", "A"])["extra"], 1)
        self.assertEqual(compare(["A"], ["B"])["replaced"], 1)
        self.assertEqual(compare(["A", "B"], ["AB"])["edits"], 0)
        self.assertEqual(compare(["A", "B"], ["AB"])["exact"], 0)
        self.assertEqual(compare(["ABC"], [])["edits"], 3)
        self.assertEqual(compare([], ["XYZ"])["edits"], 3)
        self.assertEqual(compare([], [])["exact_rows"], 1)
        with self.assertRaises(ValueError):
            compare(["A"], [" "])


class SyntheticRows(unittest.TestCase):
    def test_scoped_math(self):
        from evaluate import spans
        self.assertEqual(spans(r"~ $A$ ~ $\bar{B}$"), ["A", r"\bar{B}"])
        self.assertEqual(spans("~"), [])
        with self.assertRaises(ValueError):
            spans("$AB")
        self.assertEqual(spans("A"), [])
        from evaluate import clean_boundary
        self.assertFalse(clean_boundary("$X$ ( ~ 3 )", "M"))
        self.assertFalse(clean_boundary("~", "F"))
        self.assertTrue(clean_boundary("$A$ , $B$ ~ .", "M"))

    def test_cross_row_credit_forbidden(self):
        from evaluate import summary
        rows = [dict(page=40, row=k, expressions=words)
                for k, words in enumerate((["A"], [], ["C"], ["D"]))]
        refs = {(40, 0): ("S", "H", [], True), (40, 1): ("F", "H", ["A"], True), (40, 2): ("M", "L", ["C"], True)}
        result = summary(rows, refs)
        self.assertEqual(result["unlabelled"], 1)
        self.assertEqual(result["totals"]["all"]["exact"], 1)
        self.assertEqual(result["totals"]["all"]["edits"], 2)
        self.assertEqual(result["totals"]["empty_reference"]["extra"], 1)
        self.assertEqual(result["totals"]["formula_high"]["missing"], 1)


class Encoding(unittest.TestCase):
    def test_scale_and_roundtrip(self):
        from read import presentation, restore, PROMPT, Image, BytesIO
        for width, expected in ((1700, 3072), (400, 800)):
            f = BytesIO()
            Image.new("RGB", (width, 150), "white").save(f, format="JPEG")
            raw = f.getvalue()
            self.assertEqual(presentation(raw, "original"), (PROMPT, raw))
            at, unchanged = presentation(raw, "at")
            self.assertNotIn(chr(92), at)
            self.assertEqual(unchanged, raw)
            large, shown = presentation(raw, "large")
            self.assertEqual(large, at)
            with Image.open(BytesIO(shown)) as im:
                self.assertEqual(im.width, expected)
                self.assertEqual(im.height, round(150*expected/width))
        self.assertEqual(restore(["@bar{X}@seq Y"], "at"), [r"\bar{X}\seq Y"])
        self.assertEqual(restore(["@bar{X}"], "original"), ["@bar{X}"])


class Malformed(unittest.TestCase):
    def test_blank_output_costs_an_error(self):
        result = compare(["X", "Y"], ["X", "", "Y", "  "], count_invalid=True)
        self.assertEqual((result["exact"], result["edits"], result["extra"]), (2, 2, 2))
        with self.assertRaises(ValueError):
            compare([""], [""], count_invalid=True)

    def test_truncation_survives_resume(self):
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        import read
        from pathlib import Path
        import json
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data/linecrops/p040"
            data.mkdir(parents=True)
            read.Image.new("RGB", (70, 30)).save(data / "l00.jpg")
            with patch.object(read, "names", return_value=[(40, 0)]), \
                 patch.object(read.Reader, "check"), \
                 patch.object(read.Reader, "request", side_effect=read.Truncated) as call:
                read.study(root / "data", root / "run", "at")
                frozen = root / "run/frozen.json"
                failed, = json.loads(frozen.read_bytes())
                self.assertEqual(failed["failure"], "truncated_twice")
                self.assertEqual(failed["expressions"], [])
                self.assertEqual([json.loads(r.args[1])["max_tokens"] for r in call.call_args_list],
                                 [1024, 2048])
                frozen.unlink()
                read.study(root / "data", root / "run", "at")
                self.assertEqual(call.call_count, 2)
