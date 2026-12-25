"""Tests for fixed-position comparisons. Uses no manuscript examples."""
import unittest
from marked_score import paired, styles, compare, fnorm


class MarkedScoreTest(unittest.TestCase):
    def test_h6_rules(self):
        ref = fnorm(r"\mathfrak{A}_1")
        self.assertEqual(compare(ref, "A_1"), ("alphabet", 1))
        self.assertEqual(compare(ref, "$?$"), ("missing", 3))
        self.assertEqual(compare(ref, "A_?"), ("other", 2))
        self.assertEqual(compare(ref, r"\frak{A}_{1}"), ("exact", 0))

    def test_style_support(self):
        self.assertEqual(styles([r"\alpha", "a"]), "neither")
        self.assertEqual(styles([r"\alpha", "A"]), "plain")
        self.assertEqual(styles([r"\mathfrak{B}"]), "German")
        self.assertEqual(styles(["X", r"\mathfrak{B}"]), "both")

    def test_paired_swaps(self):
        refs = {(1, 0): ["A", "B", "C", "D"]}
        rows = [dict(page=1, row=0, arm=arm, digest="same", expressions=xs)
                for arm, xs in (("brief", ["A", "C", "B", r"\myD"]),
                                ("sheet", ["?", "B", "C", "D"]))]
        result = paired(rows, refs, {"myD": "D"})
        counts = result["counts"]["all"]
        self.assertEqual((counts["gained"], counts["lost"]), (3, 1))
        self.assertEqual(result["expanded"]["brief"]["exact"], 2)
        self.assertTrue(result["qualified"])
        for bad in [rows[:1], rows*2, rows[:1] + [dict(rows[1], expressions=["A"])],
                    rows[:1] + [dict(rows[1], digest="different")]]:
            with self.assertRaises(ValueError):
                paired(bad, refs, {})


if __name__ == "__main__":
    unittest.main()
