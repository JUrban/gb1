"""Small counterexamples and an exhaustive two-row check."""
from itertools import product
import unittest

from page_cost import costs


class PageCost(unittest.TestCase):
    def test_move(self):
        for i in [1, 2]:
            c = costs([(0, "a b", "a"), (i, "c", "b c")])
            self.assertEqual((c["tokens"], c["per_row"], c["per_block"], c["per_page"]),
                             (3, 2, 0 if i == 1 else 2, 0))

    def test_exhaustive(self):
        phrases = [" ".join(x) for n in range(3) for x in product(("a", "¤"), repeat=n)]
        for a, b, x, y in product(phrases, repeat=4):
            adjacent = costs([(0, a, x), (1, b, y)])
            separate = costs([(0, a, x), (3, b, y)])
            self.assertEqual(adjacent["per_block"], separate["per_page"])
            self.assertEqual(adjacent["per_row"], separate["per_block"])
        for rows in ([], [(1, "", ""), (0, "a", "a")], [(1, "x", "y"), (1, "", "")]):
            with self.assertRaises((ValueError, AssertionError)):
                costs(rows)
