import unittest

import numpy as np

from pairs import MODES, large, matrices, pick, winner


class Pairs(unittest.TestCase):
    def test_brute(self):
        rows = [
            [],
            [1, 2],
            [3, 0, 4],
            [4, 2, 3, 6],
            [1, 1, 1, 1],
            [9, 9, 7, 5, 4, 0],
            [6, 3, 2, 4],
        ]
        x = np.random.default_rng(42).standard_normal((10, 7))
        x /= np.linalg.norm(x, axis=1, keepdims=True)
        for mask in [np.ones(10, bool), np.arange(10) % 2 == 0, np.zeros(10, bool)]:
            scores = matrices(rows, mask, x, block=2)
            for tag, (n, rev, minimum) in MODES.items():
                expected = [
                    [winner(a, b, mask, x, n, rev, minimum)[0] for b in rows]
                    for a in rows
                ]
                np.testing.assert_allclose(scores[tag], expected, atol=1e-12)

    def test_both_large(self):
        k = np.zeros((4, 8), int)
        k[:, 6:] = [[39, 61], [40, 45], [100, 44], [60, 88]]
        f = large(k)
        self.assertEqual(f.tolist(), [False, True, False, True])
        s = matrices([[0, 1, 2, 3], [3, 2, 1, 0]], f, np.eye(4))
        self.assertEqual(s["reverse"][0, 1], 1.0)
        self.assertEqual(s["any_four"][0, 1], 0.0)
        self.assertEqual(s["four"][0, 1], -np.inf)

    def test_page_exclusion_and_ties(self):
        s = np.ones((5, 5))
        s[0, 1] = 3
        s[1, 4] = -np.inf
        qty, pairs = pick([(1, 2), (1, 3), (2, 0), (2, 1), (3, 4)], s, 20)
        self.assertEqual(qty, 7)
        self.assertEqual(pairs, [(0, 2), (1, 3)])
        self.assertRaises(ValueError, pick, [(2, 0), (1, 0)], s, 20)

    def test_offsets(self):
        x = np.eye(5)
        f = np.ones(5, bool)
        self.assertEqual(
            winner([0, 1, 2, 3, 4], [4, 3, 2, 1, 4, 3, 2, 1], f, x, 4, True, 2),
            (1, (1, 0)),
        )
