"""Verify the exact tail by enumerating signed subsets independently."""
from collections import Counter
from itertools import combinations, product
import unittest

from triage_eval import distribution, meets


class TestBudget(unittest.TestCase):
    def test_signed(self):
        for size in range(6):
            for gains in product((-2, 0, 1), repeat=size):
                for keep in range(size+1):
                    expected = Counter(sum(c) for c in combinations(gains, keep))
                    self.assertEqual(distribution(gains, keep), expected)

    def test_boundaries(self):
        def sample(s=3, n=8, length=1):
            return dict(disagreement=dict(saved=s, generated=n),
                        length=dict(saved=length), full=dict(saved=4, generated=10))
        self.assertTrue(meets(dict(pilot=sample(), near=sample(), far=sample(length=4))))
        for bad in (sample(s=2), sample(n=9), sample(length=2)):
            self.assertFalse(meets(dict(pilot=sample(), near=bad, far=sample())))
