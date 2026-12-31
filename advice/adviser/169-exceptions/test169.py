"""Truth tables versus forward chaining, plus direct score and control checks."""

import unittest
from collections import Counter
from itertools import combinations

import cv2
import numpy as np

import hand169 as h
import trial169 as a

# isort: split
import test158

t, m, q = a.t, a.m, a.q


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cv2.setNumThreads(1)
        cls.rows, cls.cut = t.pool()
        cls.images = m.f.d.l.masks()

    def test_rules(self):
        self.assertEqual((self.cut, len(self.rows)), (1536, 16896))
        for row in self.rows:
            self.assertTrue(test158.valid(t.rules(row), 8))
        # Independently enumerate all 199 unequal swaps and 132 substitutions.
        key = m.f.reference()
        accepted = set()
        count = 0
        for i, j in combinations(m.CLEAR, 2):
            if key[i] != key[j]:
                count += 1
                row = key.copy()
                row[[i, j]] = key[[j, i]]
                if test158.valid(t.rules(row), 8):
                    accepted.add(tuple(row))
        self.assertEqual((count, len(accepted)), (199, 3))
        for i in m.CLEAR:
            for v in range(1, 8):
                if key[i] == v:
                    continue
                row = key.copy()
                row[i] = v
                if test158.valid(t.rules(row), 8):
                    accepted.add(tuple(row))
        self.assertEqual(len(accepted), 10)
        self.assertEqual(
            accepted, {tuple(case.key) for case in t.cases() if case.name != "original"}
        )

    def test_sources(self):
        weights = Counter()
        for case in t.cases():
            weights[case.name] += case.weight
            np.testing.assert_equal(case.key, m.f.reference()[case.sources])
            for j in m.f.t.UNCERTAIN:
                self.assertEqual(case.sources[j], j)
            self.assertEqual(set(case.sources[m.CLEAR]) - set(m.CLEAR), set())
            match = np.all(self.rows[:, m.CLEAR] == case.key[m.CLEAR], axis=1)
            self.assertTrue(match.any())
            self.assertEqual(
                match[: self.cut].any(), case.name.startswith(("original", "control"))
            )
        self.assertEqual(len(weights), 11)
        for v in weights.values():
            self.assertAlmostEqual(v, 1)
        for _, name, ids in h.controls():
            self.assertEqual(sorted(ids), list(range(24)))
            expected = m.f.reference().copy()
            if name == "reversed":
                expected[[11, 12]] = expected[[12, 11]]
            np.testing.assert_array_equal(m.f.reference()[ids], expected)

    def test_scores(self):
        for keep in (False, True):
            bank = m.a.galleries(self.images[39], keep)
            ink = m.views(self.images[40], bank, (-2, -2), keep)[1][:, :, [0, 16, 71]]
            base = a.totals(ink)
            for case in t.cases():
                ids = case.sources
                strict, one, _ = a.predict(ink, base, ids)
                page, paired, delta = h.g.gain(ink, base, ids)
                for j in range(ink.shape[2]):
                    scores = m.f.total(
                        np.arange(24),
                        self.rows,
                        np.pad(ink[ids, :, j], ((0, 0), (1, 0))),
                    )
                    np.testing.assert_array_equal(
                        self.rows[scores.argmax()], one.page[j]
                    )
                    np.testing.assert_array_equal(
                        self.rows[scores[: self.cut].argmax()], strict.page[j]
                    )
                    self.assertAlmostEqual(
                        delta[j], scores.max() - scores[: self.cut].max()
                    )
                np.testing.assert_equal(page, one.page)
                np.testing.assert_equal(paired, strict.page)
                np.testing.assert_equal(one.flag, delta > q.TOL)

    def test_ties_and_gate(self):
        ink = np.zeros((24, 7, 1))
        predictions = a.predict(ink, a.totals(ink), np.arange(24))
        for r in a.require_both(predictions, predictions):
            self.assertTrue(r.tied[0])
            self.assertFalse(r.flag[0])
        strict, one, proof = predictions
        agree = one._replace(
            page=self.rows[[self.cut]], flag=np.array([True]), tied=np.array([False])
        )
        first = (strict, agree, proof)
        self.assertTrue(a.require_both(first, first)[2].flag[0])
        other = agree._replace(page=self.rows[[self.cut + 1]])
        self.assertFalse(a.require_both(first, (strict, other, proof))[2].flag[0])

    def test_grid(self):
        results = a.run(self.images)
        orig = results["original"]
        np.testing.assert_allclose(orig[:, :, 0, 1].mean(axis=0), 1788 / 1800)
        np.testing.assert_allclose(orig[:, :, 2, 0].mean(axis=0), 416 / 1800)
        for name, x in results.items():
            self.assertFalse(x[..., 5].any())
            self.assertTrue((x[:, 0, 2, 0] == x[:, 1, 2, 0]).all())
            np.testing.assert_allclose(
                x[:, :, :, 1], x[:, :, 0:1, 1] + x[..., 3] - x[..., 4], atol=1e-12
            )
            np.testing.assert_allclose(
                x[:, :, :, 2], x[:, :, 0:1, 2] - x[..., 6] + x[..., 7], atol=1e-12
            )
            if name.startswith(("replace", "reversal")):
                self.assertFalse(x[:, :, 0, 1].any())


if __name__ == "__main__":
    unittest.main()
