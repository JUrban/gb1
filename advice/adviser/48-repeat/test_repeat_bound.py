"""Counterexamples and exhaustive check of both length conventions."""
from fractions import Fraction
from itertools import product
import unittest

from pair_range import Item, F, report
from repeat_bound import bounds, counts


A, B, C, D = [Item(tuple("a+b="+v), None) for v in "wxyz"]
SHORT = Item(("x",), True)


class Bounds(unittest.TestCase):
    def test_slide(self):
        left, right = [A,B,C], [B,C,D]
        r = report(left, right)
        self.assertEqual((r["paths"], r["cost"]), (1, "3/5"))
        self.assertEqual(r["counts"]["pooled"]["all"]["high"], 0)
        self.assertEqual(counts(left, right), (3,3,2))
        ref = [B,C]
        self.assertEqual(counts(left, ref)[2]+counts(right, ref)[2], 2)
        d = bounds([(left, right)])
        self.assertEqual((d["mean_edits_at_least"], d["per_emitted_at_least"],
                          d["per_positive_reference_at_least"]), ("1", "1/3", "1/4"))

    def test_pages(self):
        x = bounds([([A, SHORT], []), ([], [Item(A.symbols, False)])])
        self.assertEqual((x["left"], x["right"], x["distance"]), (1,1,2))
        self.assertIsNone(bounds([([], [SHORT])])["per_emitted_at_least"])
        with self.assertRaises(ValueError):
            bounds([])

    def test_common_reference(self):
        words = [w for n in range(4) for w in product((A,B), repeat=n)]
        for left, right in product(words, repeat=2):
            d = bounds([(left, right)])
            for ref in words:
                total = F.dist(left, ref)+F.dist(right, ref)
                self.assertGreaterEqual(Fraction(total, 2), Fraction(d["mean_edits_at_least"]))
                if left or right:
                    self.assertGreaterEqual(Fraction(total, len(left)+len(right)),
                                            Fraction(d["per_emitted_at_least"]))
                if ref:
                    self.assertGreaterEqual(Fraction(total, 2*len(ref)), Fraction(d["per_positive_reference_at_least"]))
