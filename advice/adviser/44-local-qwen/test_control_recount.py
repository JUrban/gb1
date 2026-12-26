"""Check the rule on all pairs and a second implementation on every short string pair."""
import editdistance
from itertools import product
import unittest

from control_recount import accepted, distance


class Recount(unittest.TestCase):
    def test_orders(self):
        for a,b in product(("A","B","X",None), repeat=2):
            self.assertEqual(accepted({False:a, True:b}), (a,b) == ("B","A"))
        with self.assertRaises(ValueError):
            accepted({False:"B"})

    def test_sequence_distance(self):
        strings = [s for n in range(5) for s in product(("x","y"), repeat=n)]
        for a,b in product(strings, repeat=2):
            self.assertEqual(distance(a,b), editdistance.eval(a,b))


if __name__ == "__main__":
    unittest.main()
