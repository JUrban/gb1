"""Cross-check exact rank averages with enumeration, including unscored targets."""
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forward2_eval import checked_page, permutation, qualifies
from test_choice import mock, Stub
import forward2 as f


class RankTests(unittest.TestCase):
    def test_exact(self):
        for size in range(1, 6):
            keys = [(7, i) for i in range(size)]
            costs = {k: (i+1, 2*i, i%2) if i else (0, 0, 0) for i, k in enumerate(keys)}
            for ranks in product(range(3), repeat=size):
                scores = [sum(costs[k][r] for k, r in zip(keys, seq)) for seq in permutations(ranks)]
                ev, groups, fixed = permutation(costs, dict(zip(keys, ranks)))
                self.assertEqual(ev, Fraction(sum(scores), len(scores)))
                self.assertEqual(groups, 1)
                self.assertEqual(fixed, size if len(set(ranks)) == 1 else 0)

    def test_groups(self):
        costs = {(1,1): [0,2], (1,2): [2,0], (2,1): [0,9], (1,3): [1]}
        ranks = dict(zip(costs, [0,1,1,0]))
        self.assertEqual(permutation(costs, ranks), (12, 3, 2))
        for bad in (False, 2, -1):
            ranks[(1,1)] = bad
            with self.assertRaises(ValueError):
                permutation(costs, ranks)

    def test_original_rank(self):
        for fail in (True, False):
            with TemporaryDirectory() as d:
                packet = Path(d)
                mock(packet)
                page = (packet/"pages/p030.txt").read_text().replace("030", "001")
                (packet/"pages/p001.txt").write_text(page)
                server = Stub(fail)
                spec = f.design(packet, 1)
                out = packet/"out"
                rec = f.choice.send(spec, out, 1, "forward", server)
                f.save_new(out/"forward/pages/p001.json", rec)
                choices, usage = checked_page(packet, out, 1)
                self.assertEqual(usage["requests"], 2)
                self.assertEqual(usage["failed"], int(fail))
                self.assertEqual(choices[1], (0 if fail else 1, ["eins ¤ .", "zwei ¤ ."]))

    def test_boundaries(self):
        delta = dict(saved=15, gross_saved=30, gross_cost=15)
        self.assertTrue(qualifies(delta, 8, 7, Fraction(10)))
        self.assertFalse(qualifies(delta, 8, 8, Fraction(10)))
        self.assertFalse(qualifies(delta, 8, 7, Fraction(99999, 10000)))
        self.assertFalse(qualifies(dict(saved=15, gross_saved=31, gross_cost=16), 8, 7, Fraction(10)))
