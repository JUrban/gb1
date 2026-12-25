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
