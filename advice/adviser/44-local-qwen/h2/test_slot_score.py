"""Synthetic coverage, order and abstention tests."""
from unittest import TestCase
from slot_score import ARMS, compare, selected, summarize


class TestScores(TestCase):
    def test_missing_slots(self):
        report = compare([["A"], ["B"], ["C"]], ["?", "A", "B"])
        self.assertEqual(report["fixed_exact"], 0)
        self.assertEqual(report["equal_count_lcs"], 2)
        self.assertEqual(report["edits"], 1)
        self.assertEqual(report["abstained"], 1)
        report = compare([["FRA"]], ["A"])
        self.assertEqual(report["plain_exact"], 1)
        self.assertEqual(report["exact"], 0)
        self.assertEqual(compare([], ["x"])["extra"], 1)

    def test_coverage_includes_unmarked_rows(self):
        texts = {(1, 0): "a", (1, 1): "¤", (1, 2): "¤¤", (1, 3): "¤"}
        refs = {(1, 0): [["B"]], (1, 1): [["A"], ["C"]], (1, 3): []}
        rows = [dict(arm=arm, page=1, row=i, expressions=["A"]*texts[1, i].count("¤"),
                     call=None, visual_tokens=200) for i in [1, 2, 3] for arm in ARMS]
        result = summarize(refs, texts, rows)
        self.assertEqual(result["coverage"]["inaccessible"], 1)
        self.assertEqual(result["coverage"]["max_exact"], 1)
        self.assertEqual(result["coverage"]["unscored_slots"], 2)
        self.assertEqual(result["arms"]["thumb"]["total"]["references"], 3)
        self.assertEqual(result["arms"]["thumb"]["total"]["extra"], 1)
        with self.assertRaises(ValueError):
            summarize(refs, texts, rows[:-1])
        with self.assertRaises(ValueError):
            selected(b"", (1, 2))


if __name__ == "__main__":
    import unittest
    unittest.main()
