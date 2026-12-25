from itertools import product
import unittest

from editor_control import control, distribution


class Control(unittest.TestCase):
    def test_exact_rotation(self):
        for n in range(1, 8):
            windows = [(i, j) for i in range(n) for j in range(i+1, n+1)]
            for bits in product(range(2), repeat=n):
                bad = [i for i in range(n) if bits[i]]
                scores = distribution(n, bad, windows)
                for k, score in enumerate(scores):
                    shifted = bits[k:] + bits[:k]
                    self.assertEqual(score, sum(any(shifted[i:j]) for i, j in windows))

    def test_multiple_pages_and_coincident_flags(self):
        sample = dict(n=4, bad=[0], windows=[[0, 1], [0, 1]])
        stats = control([sample, sample])
        self.assertEqual(stats["hits"], 4)
        self.assertEqual(stats["expected_hits"], 1.)
        self.assertEqual(stats["fraction_at_least_observed"], 1/16)
        with self.assertRaises(ValueError):
            distribution(4, [1, 1], [])
