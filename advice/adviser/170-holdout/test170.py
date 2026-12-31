"""Independent checks of holdout, scoring, ties and prior controls."""

import unittest
from itertools import combinations, product

import cv2
import numpy as np

import hold170 as h

# isort: split
import hand169

m = h.m


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cv2.setNumThreads(1)
        cls.images = m.f.d.l.masks()

    def test_inventory(self):
        quarters = {1, 2, 7, 10, 11}
        halves = {0, 3, 4, 12, 15, 16}
        self.assertCountEqual(h.FOLDS, product(quarters, halves))
        for i, j in h.FOLDS:
            tables = h.sources((i, j))
            self.assertEqual(tables.shape, (22, 24))
            self.assertCountEqual(
                map(tuple, tables[:20, 11:13]), product(quarters - {i}, halves - {j})
            )
            for row in tables[:20]:
                self.assertEqual(set(row), set(range(24)) - {i, j})
            for row in tables[20:]:
                self.assertEqual(sorted(row), list(range(24)))
            for row in tables:
                np.testing.assert_array_equal(row[h.REST], tables[0, h.REST])
                self.assertEqual(tuple(row[[17, 20]]), (17, 20))
            np.testing.assert_array_equal(h.KEY[tables[:-1]], np.tile(h.KEY, (21, 1)))
            self.assertEqual(tuple(tables[-2, 11:13]), (i, j))
            self.assertEqual(tuple(tables[-1, 11:13]), (j, i))

    def test_rectangles(self):
        # Even the unions of the Small crop windows over all shifts are disjoint.
        offsets = np.array(m.s.SHIFTS)
        lower, upper = offsets.min(axis=0), offsets.max(axis=0)
        rects = np.array(m.boxes()).reshape(-1, 2, 2) + [lower, upper]
        for i, j in combinations(range(len(rects)), 2):
            if i % 24 != j % 24:
                overlap = np.minimum(rects[i, 1], rects[j, 1]) - np.maximum(
                    rects[i, 0], rects[j, 0]
                )
                self.assertTrue((overlap <= 0).any())

    def test_poison(self):
        rng = np.random.default_rng(170)
        ink = rng.normal(size=(24, 7, 2))
        for held in h.FOLDS:
            cal = h.sources(held)[:-2]
            poisoned = ink.copy()
            poisoned[list(held)] = np.nan
            before = h.search(ink, cal)
            after = h.search(poisoned, cal)
            self.assertTrue(np.isfinite(after[2]).all())
            for a, b in zip(before, after, strict=True):
                np.testing.assert_array_equal(a, b)

    def test_order(self):
        rows, cut = h.candidates(True)
        self.assertEqual((len(rows), cut), (4608, 1536))
        unique = set(map(tuple, rows))
        self.assertEqual(len(unique), len(rows))
        self.assertTrue(unique <= set(map(tuple, h.t.pool()[0])))
        for case in h.t.cases():
            if case.name.startswith("replace"):
                self.assertFalse(
                    (rows[:, m.CLEAR] == case.key[m.CLEAR]).all(axis=1).any()
                )

    def test_direct(self):
        for order_only in (False, True):
            self.compare_all_rows(order_only)

    def compare_all_rows(self, order_only):
        rows, cut = h.candidates(order_only)
        for keep in (False, True):
            bank = m.a.galleries(self.images[39], keep)
            ink = m.views(self.images[40], bank, (-2, -2), keep)[1][:, :, [0, 36, 71]]
            for held in (h.PAIR, h.FOLDS[0], h.FOLDS[-1]):
                tables = h.sources(held)
                one, strict, gain = h.search(ink, tables, order_only)
                for index, ids in enumerate(tables):
                    scores = sum(ink[src, rows[:, j] - 1] for j, src in enumerate(ids))
                    for pool, winner in [(scores, one), (scores[:cut], strict)]:
                        best = pool.max(axis=0)
                        tied = (np.abs(pool - best) <= 1e-10).sum(axis=0) > 1
                        np.testing.assert_array_equal(
                            np.where(tied, -1, pool.argmax(axis=0)), winner[index]
                        )
                    np.testing.assert_allclose(
                        scores.max(axis=0) - scores[:cut].max(axis=0),
                        gain[index],
                        atol=1e-12,
                    )

    def test_stop(self):
        zero = np.zeros((24, 7, 1))
        with self.assertRaisesRegex(ValueError, "tied test"):
            list(h.evaluate([zero, zero], h.sources(h.PAIR)))

    def test_grid(self):
        data = h.run(self.images)
        controls = hand169.run(self.images)
        for (mode, (i, j)), trial in data.items():
            self.assertEqual(trial.gain.shape, (22, 1800))
            cal = trial.gain[:-2]
            limit = np.partition(cal.ravel(), 34199)[34199]
            self.assertEqual(limit, h.limit(cal))
            self.assertLessEqual(np.count_nonzero(cal > limit + 1e-10), 1800)
            self.assertFalse(trial.baseline[1].any())
            if mode == "upper":
                lower = data["both", (i, j)].gain
                self.assertTrue((trial.gain >= lower).all())
                np.testing.assert_array_equal(trial.gain[-2:], lower[-2:])
            elif i == 11:
                old = "both square" if mode == "both" else mode
                for k, name in enumerate(("unchanged", "reversed")):
                    gain, exact, baseline = controls[old, j + 1, name]
                    np.testing.assert_allclose(trial.gain[k - 2], gain, atol=1e-12)
                    np.testing.assert_array_equal(trial.exact[k], exact)
                    np.testing.assert_array_equal(trial.baseline[k], baseline)


if __name__ == "__main__":
    unittest.main()
