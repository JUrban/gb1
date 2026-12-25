import unittest
from itertools import product

from reach import direct, opportunities


class Reachability(unittest.TestCase):
    def test_alignment_ties(self):
        self.assertEqual(opportunities(["b", "b"], ["b"]), {("delete", 0, ""), ("delete", 1, "")})
        moves = opportunities(["a", "b"], ["b", "a"])
        self.assertEqual({k for k, _, _ in moves}, {"replace", "insert", "delete"})

    def test_all_short_pairs(self):
        rows = [list(z) for n in range(5) for z in product("ab", repeat=n)]
        for x in rows:
            for y in rows:
                self.assertEqual(opportunities(x, y), direct(x, y, "abc"))
