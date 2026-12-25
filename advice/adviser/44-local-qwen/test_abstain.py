from collections import Counter
import unittest

from abstain import design, match, SCHEMA
from abstain_score import classify


class Abstain(unittest.TestCase):
    def setUp(self):
        self.cases = design([(("A", "1"), ("B", "2"), ("C", "3"))])

    def test_equal_counts_and_unchanged_original(self):
        counts = Counter((c["query"], c["present"], c["clipped"]) for c in self.cases)
        self.assertEqual(len(counts), 12)
        self.assertEqual(set(counts.values()), {2})
        self.assertEqual(len(match.SCHEMA["properties"]["match"]["enum"]), 2)
        self.assertEqual(len(SCHEMA["properties"]["match"]["enum"]), 3)

    def test_always_left(self):
        cases = [c for c in self.cases if not c["clipped"] and c["present"]]
        counts = classify(cases, [{"choice": "left"}] * 6)
        self.assertEqual(counts["raw_correct"], 3)
        self.assertEqual(counts["inconsistent"], 3)
        self.assertEqual(counts["right_accept"], 0)

    def test_missing_and_false_accepts(self):
        cases = [c for c in self.cases if c["clipped"] and not c["present"]]
        counts = classify(cases, [{"choice": "neither"}] * 6)
        self.assertEqual(counts["raw_correct"], 6)
        self.assertEqual(counts["neither_twice"], 3)
        choices = [{"choice": "left" if c["left"] < c["right"] else "right"} for c in cases]
        self.assertEqual(classify(cases, choices)["wrong_accept"], 3)
        with self.assertRaises(ValueError):
            classify(cases[:-1], choices[:-1])
