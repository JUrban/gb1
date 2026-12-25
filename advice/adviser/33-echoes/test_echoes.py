import unittest

import numpy as np

from echoes import grams, objects, ordered_scores, rotation, selection, text_scores
from experiment import candidates, evaluate, keep, prepare


class Search(unittest.TestCase):
    def test_brute(self):
        rng = np.random.default_rng(42)
        x = rng.normal(size=(24, 6))
        x /= np.linalg.norm(x, axis=1, keepdims=True)
        q = [[1, 4, 9, 10], [], [6, 12, 17], [11]]
        g = [[], [1, 2], [9, 4, 1], [], [10, 12, 17, 6, 9], [7]]
        for (n, rev), s in ordered_scores(q, g, x, block=2).items():
            for i, a in enumerate(q):
                for j, b in enumerate(g):
                    sims = []
                    for u in range(len(a) - n + 1):
                        for v in range(len(b) - n + 1):
                            seq = b[v : v + n]
                            if rev:
                                seq = seq[::-1]
                            sims.append(
                                sum(
                                    x[h] @ x[k]
                                    for h, k in zip(a[u : u + n], seq, strict=True)
                                )
                                / n
                            )
                    self.assertAlmostEqual(s[i, j], max(sims, default=-np.inf))

    def test_short(self):
        x = np.eye(2)
        s = ordered_scores([[1], []], [[], [1]], x)
        self.assertEqual(selection(s[1, 0], np.ones((2, 2), dtype=bool)), [[1], []])
        self.assertEqual(selection(s[2, 0], np.ones((2, 2), dtype=bool)), [[], []])

    def test_order_and_tie(self):
        keys = np.array(
            [[8, 11, 1, 6, 50], [8, 11, 1, 3, 75], [8, 11, 1, 1, 50], [8, 11, 0, 1, 40]]
        )
        self.assertEqual(objects(keys, [(8, 11), (8, 12)], 1), [[2, 0, 1], []])
        s = np.array([[0.4, 0.4, 0.7, 0.5, 0.4]])
        self.assertEqual(
            selection(s, np.array([[1, 1, 0, 1, 1]], dtype=bool)), [[3, 0, 1]]
        )

    def test_rotation(self):
        p = rotation([(2, 3), (1, 3), (2, 2), (4, 1)], [3, 0, 3, 1], {1: 0, 4: 0, 2: 2})
        self.assertEqual(p.tolist(), [2, 3, 0, 1])

    def test_pairs_with_gaps(self):
        ex = [{0: "a", 1: "b"}, {0: "b", 1: "a"}, {1: "a", 3: "b"}]
        self.assertEqual(grams(ex[2], 2), set())
        s = text_scores([["a", "b"]], ex, np.ones((1, 3), dtype=bool))
        self.assertEqual(s.tolist(), [[4, 2, 2]])

    def test_exclusions(self):
        for k in [(22, 20), (32, 1), (33, 99), (58, 2), (59, 12)]:
            self.assertFalse(keep(k))
        q, g = [(1, 1)], [(1, 0), (2, 2), (3, 3)]
        f = {1: 1, 2: 1, 3: 2}
        self.assertEqual(candidates(q, g, f, False).tolist(), [[False, False, True]])
        self.assertEqual(candidates(q, g, f, True).tolist(), [[False, True, True]])

    def test_positions(self):
        q = {
            (1, 3): (["auf"], {"auf", "die"}, ["auf", "die", "funktion", "die", "die"])
        }
        idx = prepare(
            {
                (2, 2): dict(enumerate(["auf", "die", "funktion", "die"])),
                (2, 3): {2: "funktion", 4: "die"},
            }
        )
        s = evaluate(q, idx, [[0, 1]])
        self.assertEqual(s[2, "all"], {(0, 1), (0, 2), (0, 3)})
        self.assertEqual(s[2, "five"], {(0, 2)})
        self.assertEqual(s[2, "first"], s[2, "all"])
        self.assertIn((0, 0), s[3, "all"])
        self.assertEqual(evaluate(q, idx, [[1]])[2, "all"], set())


if __name__ == "__main__":
    unittest.main()
