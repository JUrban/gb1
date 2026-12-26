"""Synthetic ternary agreement patterns."""
from itertools import product
import unittest

from control_stability import VALUES, changes, index


class Stability(unittest.TestCase):
    def test_patterns(self):
        rows = [(0,r) for r in product(VALUES, repeat=3)]
        result = changes(rows)
        self.assertEqual(result["patterns"], dict(identical=3, only_other=6, only_again=6,
                                                    only_old=6, three_different=6))
        for pair in result["pairs"].values():
            self.assertEqual(pair["different"], 18)
            self.assertEqual(pair["opposite"], 6)
            self.assertEqual(pair["by_run"], [18,0,0,0,0,0])

    def test_incomplete(self):
        row = dict(condition="image", page=3, row=0, reverse=False, call=True, answer="draft")
        for bad in ([row,row], [dict(row,call=False)], [dict(row,answer="x")]):
            with self.assertRaises(ValueError):
                index(bad,"image")


if __name__ == "__main__":
    unittest.main()
