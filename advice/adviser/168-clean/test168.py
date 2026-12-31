"""Check 168 against original image scores and exhaustive searches."""

import unittest
from math import prod

import cv2
import numpy as np

import clean168 as m

q = m.q


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cv2.setNumThreads(1)
        cls.images = m.f.d.l.masks()
        cls.factors = q.c.factors()

    def test_grouping(self):
        (left, rows), groups = q.layout()
        self.assertEqual(prod(len(vals) for _, vals in self.factors), 44513280)
        self.assertEqual(
            len(rows) * 2415 * prod(rs.shape[1] for _, rs, _ in groups), 44513280
        )
        self.assertEqual(
            sorted([*left, *(i for slots, _, _ in groups for i in slots)]),
            list(range(24)),
        )
        # Check the Cartesian product of per-shape placements for selected bases.
        cols, large = self.factors[1]
        for b in (0, 135, 878, 2414):
            expected = large.reshape(2415, 768, -1)[b]
            flat = np.zeros((768, 24), dtype=np.uint8)
            indices = np.indices([rs.shape[1] for _, rs, _ in groups]).reshape(
                len(groups), -1
            )
            for picks, (slots, rs, ids) in zip(indices, groups, strict=True):
                flat[:, slots] = rs[ids[b], picks]
            self.assertEqual(set(map(tuple, flat[:, cols])), set(map(tuple, expected)))

    def test_ties_and_exclusions(self):
        for _, _, ties in q.solve(np.zeros((24, 7, 2))):
            self.assertTrue(ties.all())
        self.assertEqual(set(range(24)) - set(m.CLEAR), {17, 20})
        page = m.f.reference().copy()
        page[[17, 20]] = 0
        hits = m.grade(page[None, :], np.array([False]))
        self.assertEqual(int(hits.sum()), 22)

    def test_direct(self):
        rng = np.random.default_rng(168)
        trials = [rng.normal(size=(24, 7)) for _ in range(2)]
        for keep in (False, True):
            bank = m.a.galleries(self.images[39], keep)
            for shift, g in [((0, 0), 16), ((-2, -2), 0), ((2, 1), 71)]:
                crops = m.views(self.images[40], bank, shift, keep)
                trials.extend(crops[:, :, :, g])
        ink = np.stack(trials, axis=-1)
        winners = {name: pred for name, pred, tied in q.solve(ink) if not tied.any()}
        for i, trial in enumerate(trials):
            scores = np.pad(trial, ((0, 0), (1, 0)))
            for cols, vals in self.factors:
                direct = m.f.total(cols, vals, scores)
                self.assertEqual(np.count_nonzero(direct >= direct.max() - q.TOL), 1)
                np.testing.assert_array_equal(
                    winners["proof"][i, cols], vals[direct.argmax()]
                )
            for name, pool in zip(("adjacent", "free"), q.linked(), strict=True):
                np.testing.assert_array_equal(
                    winners[name][i], q.ret.choose(pool, scores)
                )

    def test_raw_center(self):
        for keep, counts in ((False, [0, 20, 62, 72]), (True, [0, 0, 66, 72])):
            bank = m.a.galleries(self.images[39], keep)
            ink = m.views(self.images[40], bank, (0, 0), keep)[0]
            old = np.stack(
                [mat[:, 1:] for _, mat in m.f.galleries(self.images, keep)], axis=-1
            )
            np.testing.assert_allclose(ink, old, atol=1e-12, rtol=0)
            for (_, pages, ties), n in zip(q.solve(ink), counts, strict=True):
                self.assertEqual(m.grade(pages, ties).all(axis=1).sum(), n)

    def test_transfer(self):
        prior, _ = m.a.transfer(self.images)
        for keep in (False, True):
            for name, hits, ties in m.compare(self.images, keep):
                self.assertFalse(ties.any())
                if name == "local":
                    np.testing.assert_array_equal(
                        hits, prior[:, int(keep), :2].transpose(0, 1, 3, 2)
                    )
                steps, examples = m.grouped_changes(hits)
                delta = hits.sum(axis=-1).astype(int)
                for j, value in enumerate(examples):
                    self.assertEqual(value, delta[:, 1, j].sum() - delta[:, 0, j].sum())
                for i, value in enumerate(steps):
                    self.assertEqual(value, delta[i, 1].sum() - delta[i, 0].sum())


if __name__ == "__main__":
    unittest.main()
