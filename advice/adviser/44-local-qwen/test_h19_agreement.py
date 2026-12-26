from collections import Counter
from itertools import combinations
from unittest import TestCase

from h19_agreement import agreement, fixed, law


class TestAgreement(TestCase):
    def test_exhaustive(self):
        for n in range(11):
            for r in range(n+1):
                for c in range(n+1):
                    observed = Counter()
                    for right in combinations(range(n), c):
                        observed[sum((i < r) == (i in right) for i in range(n))] += 1
                    self.assertEqual(observed, law(n, r, c))

    def test_margins(self):
        self.assertEqual(fixed([[34, 2], [2, 2]])["expected"], 0.82)
        self.assertEqual(fixed([[10, 0], [0, 0]])["upper"], 1.)
        self.assertEqual(fixed([[2, 0], [0, 2]])["exact_upper"], "1/6")
        self.assertEqual(fixed([[0, 2], [2, 0]])["exact_upper"], "1")
        self.assertIsNone(fixed([[0, 0], [0, 0]])["upper"])
        with self.assertRaises(ValueError):
            fixed([[2, 3], [4, -1]])

    def test_unresolved(self):
        labels = [("chain", "undecided"), ("transcription", "chain"), ("chain", "chain")]
        summary = agreement(labels)
        self.assertEqual(summary["coverage"], [[1, 0, 1], [1, 0, 0], [0, 0, 0]])
        self.assertEqual(summary["common_decisions"]["common"], 2)
        with self.assertRaises(ValueError):
            agreement([("other", "chain")])
