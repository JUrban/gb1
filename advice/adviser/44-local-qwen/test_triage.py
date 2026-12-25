from fractions import Fraction
import unittest

from triage import features, order


class Features(unittest.TestCase):
    def test_features(self):
        self.assertEqual(features(["eins ¤"]), (0, 1))
        self.assertEqual(features(["a b", "a ¤", "a  ¤", "a b ,", "a b", "B c"]), (1, 2))
        self.assertEqual(features(["x", "x !", "X"]), (Fraction(1, 2), 1))
        self.assertEqual(features(["123", "¤"]), (1, 1))

    def test_rank(self):
        items = [dict(page=p, index=i, cost=c)
                 for p, i, c in ((4, 1, "1/2"), (2, 1, "1/2"), (4, 0, "1/2"), (5, 0, "501/1000"))]
        self.assertEqual(order(items, "cost"), [3, 1, 2, 0])
