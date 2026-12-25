import unittest

import numpy as np

from parallels import best_scores, identify, matches, triples


class TripleTest(unittest.TestCase):
    def test_straddle(self):
        rows, offsets, windows = triples([[], [0], [1, 2], [9, 8, 7, 6], [], [4, 5, 6]])
        self.assertEqual(rows.tolist(), [3, 5])
        self.assertEqual(offsets.tolist(), [0, 2])
        self.assertEqual(windows.tolist(), [[9, 8, 7], [8, 7, 6], [4, 5, 6]])

    def test_twoways(self):
        from echoes import ordered_scores

        rng = np.random.default_rng(77)
        x = rng.normal(size=(64, 11))
        x /= np.linalg.norm(x, axis=1, keepdims=True)
        a = [[0, 3, 7, 1], [], [3, 5], [1, 2, 3], [], [1, 4, 7, 9, 12, 23]]
        b = [[4, 7, 9], [0, 9, 7, 3, 0], [], [59], [5, 18, 3]]
        independent = ordered_scores(a, b, x, block=3)
        scores = best_scores(a, b, x, block=2)
        for k in (0, 1):
            np.testing.assert_allclose(scores[k], independent[3, k], atol=1e-14)
        self.assertAlmostEqual(scores[1, 0, 1], 1)
        self.assertAlmostEqual(scores[0, 5, 0], 1)

    def test_labels(self):
        names = {1: "aus", 2: "der", 3: "formel", 4: "die"}
        self.assertEqual(identify([{1}, {2}, {3}], names), ["aus", "der", "formel"])
        for bounds in [
            [{2}, {3}, {3}],
            [{2}, set(), {4}],
            [{1}, {2, 3}, {4}],
            [{1}, {2}, {4}],
            [{3}, {2}, {1}],
        ]:
            self.assertIsNone(identify(bounds, names))
        self.assertIsNone(identify([{1}, {2}, {3}], {1: "a", 2: "b", 3: "c"}))

    def test_overlap(self):
        for reading, expected in [
            (["b", "c"], (True, False)),
            (["a", "b", "c"], (True, True)),
            (["a", "c"], (False, False)),
            (["a", "b", "x", "b", "c"], (True, False)),
        ]:
            self.assertEqual(matches(reading, ["a", "b", "c"]), expected)
