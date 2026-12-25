import unittest

from primer_score import ARMS, TARGET, cases, results, styled_exact


class PrimerScores(unittest.TestCase):
    def test_style_disagreement_separate_from_primary_measure(self):
        for plain in (False, True):
            self.assertEqual(styled_exact([r"\frA\seq X"], [r"\mathfrak{A}\to X"], plain), 1)
            self.assertEqual(styled_exact([r"\frA"], ["A"], plain), int(plain))
            self.assertEqual(styled_exact(["."], [","], plain), 0)
            self.assertEqual(styled_exact([r"\frA"], ["B"], plain), 0)

    def test_extra_repetitions_missing_pages_and_invalid_blank(self):
        rows = [dict(page=p, row=i, arm=a, expressions=["x"] if a == "illustrated" else ["y", "y", ""])
                for p, i, a in cases()]
        old = [dict(r, expressions=[]) for r in rows if r["arm"] == ARMS[0]]
        refs = {(p, 0): ("M", "H", ["x"], True) for p in TARGET}
        counts = results(rows, old, refs, ["y"])
        self.assertTrue(counts["qualified"])
        self.assertEqual(counts["arms"]["text"]["guide_excess"], 10)
        self.assertEqual(counts["arms"]["text"]["blank"], 5)
        self.assertEqual(counts["arms"]["illustrated"]["overall"]["exact"], 5)
        with self.assertRaises(ValueError):
            results(rows[:-1], old, refs, ["y"])


if __name__ == "__main__":
    unittest.main()
