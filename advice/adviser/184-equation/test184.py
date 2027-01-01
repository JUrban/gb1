"""Replay equation draws, selections and transferred readings on the photographs."""

import unittest
from itertools import product

import numpy as np

import equation184 as e

# isort: split
from test183 import replay


def direct(images, pool, twos):
    """Use distances to both boxes, then enumerate shared draws of 8 by hand."""
    desc = e.c.t.s.r.descriptor
    measure = e.c.s.measurements
    out = np.zeros((25, 10, 8, 4))
    for refs, labels in pool.banks:
        ends = pool.endings[8]
        formulas = [x for x, d in zip(refs, labels, strict=True) if d == 8]
        options = ends + formulas
        sizes = np.array(list(map(measure, options)))
        examples = pool.fours + twos + options
        vectors = [np.array([desc(x, k) for x in examples]) for k in (False, True)]
        draws = list(product(range(len(ends)), range(len(ends), len(options))))
        for q, (a, b) in enumerate(zip(*images, strict=True)):
            cost = np.mean(
                [np.sum((sizes - measure(x)) ** 2, axis=1) for x in (a, b)], axis=0
            )
            hit = []
            for x in (a, b):
                both = np.ones((10, 8, len(options)), dtype=bool)
                for k, v in enumerate(vectors):
                    d = ((v - desc(x, bool(k))) ** 2).sum(1)
                    # Only a unique 4 in both views can satisfy the equation.
                    both &= d[:10, None, None] + 2e-10 < np.minimum(
                        d[None, 10:18, None], d[None, None, 18:]
                    )
                hit.append(both)
            for i, j in draws:
                choices = [
                    t for t in (i, j) if cost[t] <= min(cost[i], cost[j]) + 1e-10
                ]
                for t in choices:
                    left, right = (x[:, :, t].astype(float) for x in hit)
                    credit = np.stack(
                        [left * right, (left + right) / 2, left, right], axis=-1
                    )
                    out[q] += credit / (len(pool.banks) * len(draws) * len(choices))
    return out


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train, cls.text, cls.photos, cls.pool = e.c.inputs()
        cls.twos = list(e.s.b.references(cls.pool).values())
        cls.images = e.factors(cls.train)
        cls.scores = e.scores(cls.images, cls.pool, cls.twos)

    def test_equation(self):
        a, b = np.meshgrid([0, 2, 4, 8], [0, 2, 4, 8])
        credit = e.credit(a, b)
        np.testing.assert_array_equal(credit[..., 0], (a == 4) & (b == 4))
        np.testing.assert_array_equal(credit[..., 1], ((a == 4) * 0.5 + (b == 4) * 0.5))
        self.assertEqual(credit[..., 0].sum(), 1)

    def test_separation(self):
        hidden = self.train._replace(
            marks=[r._replace(digit=-1) for r in self.train.marks]
        )
        for a, b in zip(e.factors(hidden), self.images, strict=True):
            self.assertTrue(all(x is y for x, y in zip(a, b, strict=True)))
        train = {self.photos[p] for p in (35, 39, 40, 47)}
        self.assertFalse(train & {self.photos[r.page] for r in self.text.marks})
        self.assertEqual(self.scores.shape, (25, 10, 8, 4))

    def test_shared_draws(self):
        expected = direct(self.images, self.pool, self.twos)
        np.testing.assert_allclose(self.scores, expected, atol=1e-10, rtol=0)

    def test_choices(self):
        for x in [*self.scores, self.scores.mean(0)]:
            weights = e.choices(x)
            np.testing.assert_allclose(weights.sum((1, 2)), 1)
            np.testing.assert_allclose(weights[0], 1 / 80)
            for w, y in zip(weights[1:5], x.transpose(2, 0, 1), strict=True):
                best = np.isclose(y, y.max(), rtol=0, atol=1e-10)
                np.testing.assert_allclose(w, best / best.sum())
            np.testing.assert_allclose(weights[5].sum(1), weights[1].sum(1))
            np.testing.assert_allclose(weights[5].sum(0), 1 / 8)
            np.testing.assert_allclose(weights[6].sum(0), weights[1].sum(0))
            np.testing.assert_allclose(weights[6].sum(1), 1 / 10)

    def test_targets(self):
        scores = e.s.read(self.text, self.pool, self.twos)
        for j, two in enumerate(self.twos):
            np.testing.assert_allclose(
                scores[:, :, :, j],
                replay(self.text, self.pool, two),
                atol=1e-10,
                rtol=0,
            )
        groups = e.s.targets(self.text.marks, scores)
        for k, ix in (
            ("rest", [5, 8, 50, 53, 79]),
            ("101", [101]),
            ("list", [3, 7, 17, 53, 66, 76, 79, 108]),
        ):
            ids = [
                i
                for i, r in enumerate(self.text.marks)
                if r.page in ix and r.digit == (2 if k == "list" else 4)
            ]
            np.testing.assert_allclose(groups[k], scores[ids].mean(0))
        np.testing.assert_allclose(
            groups["4"], (3 * groups["rest"] + groups["101"]) / 4
        )


if __name__ == "__main__":
    unittest.main()
