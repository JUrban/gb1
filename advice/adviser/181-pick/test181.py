"""Check photograph isolation, rankings, decisions and sensitivity to page weights."""

import unittest
from itertools import combinations

import numpy as np

import evaluate181 as e
import pick181 as p
import weight181 as w

# isort: split
from test178 import explicit
from test179 import score


def contributions(images):
    """Independently accumulate products in the original flat coordinate order."""
    total = np.zeros((8, 16, 3))
    # 36 entries per block, 18 per cell row in a block, three blocks per row.
    row = np.arange(324) // 108 + np.arange(324) % 36 // 18
    for keep in (False, True):
        v = np.array([p.t.s.r.descriptor(x, keep) for x in images])
        for i, mask in enumerate((row < 2, row >= 2, row >= 0)):
            total[:, :, i] += v[:8, mask] @ v[:, mask].T / 2
    return total


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs, cls.subs, cls.sources = p.examples()
        cls.pairs = p.similarities(cls.refs, cls.subs)
        cls.picks = p.select(cls.pairs, cls.sources)
        cls.train, cls.text, cls.photos, cls.pool = p.b.c.inputs()
        cls.images = [*cls.refs.values(), *cls.subs]
        cls.scores = np.stack(
            p.b.f.rates(cls.text, cls.photos, cls.pool, cls.images), axis=1
        )

    def test_sources(self):
        self.assertEqual(
            list(self.refs), ["p1", "p4", "p5", "p13", "p16", "p17", "40.03a", "40.03b"]
        )
        seen = {self.photos[i] for i in (40, 83, 93)}
        self.assertFalse(seen & {self.photos[r.page] for r in self.text.marks})
        old = p.b.references(self.pool)
        subs, weights = p.b.f.m.controls(self.train, self.photos)
        for x, y in zip(self.images, [*old.values(), *subs], strict=True):
            np.testing.assert_array_equal(x, y)
        np.testing.assert_allclose(weights, np.where(self.sources == 83, 1 / 14, 1 / 2))
        self.assertEqual(
            [r.page for r in self.train.marks if r.digit == 2], self.sources.tolist()
        )

    def test_every_selection(self):
        direct = contributions(self.images)
        np.testing.assert_allclose(self.pairs, direct, atol=1e-12, rtol=0)
        a = direct[:, 8:][:, self.sources == 83].mean(1)
        z = direct[:, 8:][:, self.sources == 93].squeeze(1)
        self.assertEqual(len(self.picks), 71)
        for size in (4, 8):
            for ids in combinations(range(8), size):
                peer = np.array(
                    [
                        np.mean([direct[i, j] for j in ids if j != i], axis=0)
                        for i in ids
                    ]
                )
                panel = np.stack(
                    [peer, (a + z)[list(ids)] / 2, a[list(ids)], z[list(ids)]]
                )
                np.testing.assert_allclose(
                    p.means(self.pairs, self.sources, ids), panel, rtol=0, atol=1e-12
                )
                # No tie at the top on the real panels.
                sorted_scores = np.sort(panel, axis=1)
                self.assertTrue(
                    (sorted_scores[:, -1] - sorted_scores[:, -2] > 1e-10).all()
                )
                np.testing.assert_array_equal(
                    self.picks[ids], np.asarray(ids)[panel.argmax(1)]
                )

    def test_ties(self):
        x = np.array([[[1.0, 1.0, 1.0], [1.0, 1.0 + 5e-11, 1.0 + 2e-10]]])
        np.testing.assert_array_equal(p.choose(x, (3, 5)), [[3, 3, 5]])

    def test_replay(self):
        for im, x in zip(self.images, self.scores, strict=True):
            # 179 enumerates the pairs and compares squared distances.
            independent = score(self.text, self.photos, self.pool, im)
            np.testing.assert_allclose(x[0], independent, atol=1e-10, rtol=0)
        for cols in (slice(0, 3), slice(4, 7)):
            np.testing.assert_allclose(
                self.scores[..., cols].sum(-1), 100, atol=1e-10, rtol=0
            )

    def test_contrast(self):
        (index,) = np.flatnonzero(self.sources == 93)
        images = self.subs[index], self.refs["p5"]
        results = e.contrast(self.text, self.pool, *images)
        self.assertEqual(len(results), 8)
        for j, image in enumerate(images):
            calls = np.mean(
                [
                    explicit(self.text, self.pool, bank, image)[
                        :, self.pool.names.index("40.p2"), :3
                    ]
                    for bank in self.pool.banks
                ],
                axis=0,
            )
            for mark, x in zip(self.text.marks, calls, strict=True):
                if mark.digit == 4:
                    np.testing.assert_allclose(
                        results[mark.page, mark.name][j], x, rtol=0, atol=1e-10
                    )

    def test_sets(self):
        y = self.scores[:8]
        base = y[np.array(p.FOURS)].mean(1)
        np.testing.assert_allclose(base.mean(0), y.mean(0))
        values = e.outcomes(self.picks, y, p.FOURS)
        for j in range(4):
            for k in range(3):
                choices = [self.picks[ids][j, k] for ids in p.FOURS]
                weights = np.bincount(choices, minlength=8)
                mean = np.average(y, weights=weights, axis=0)
                np.testing.assert_allclose(
                    values[:, j, k].mean(0), mean, rtol=0, atol=1e-10
                )
                diff = [
                    y[i, 0, 0] - np.mean([y[q, 0, 0] for q in ids])
                    for i, ids in zip(choices, p.FOURS, strict=True)
                ]
                np.testing.assert_allclose(values[:, j, k, 0, 0] - base[:, 0, 0], diff)
        self.assertEqual(e.tally(values[:, 1, 1, 0, 0] - base[:, 0, 0]), (67, 0, 3))

    def test_intervals(self):
        _, _, a, z = p.means(self.pairs, self.sources, p.ALL)
        for x, y in zip(a.T, z.T, strict=True):
            rows = sorted(w.intervals(x, y))
            last = 0.0
            for lo, hi, winner in rows:
                self.assertAlmostEqual(lo, last)
                for weight in (lo, (lo + hi) / 2, hi):
                    scores = (1 - weight) * x + weight * y
                    self.assertAlmostEqual(scores[winner], scores.max())
                last = hi
            self.assertEqual(last, 1.0)
        np.testing.assert_array_equal((7 * a + z).argmax(0), [0, 0, 0])


if __name__ == "__main__":
    unittest.main()
