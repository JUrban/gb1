"""Check the split, all centered comparisons and the exploratory source shifts."""

import unittest
from collections import Counter
from itertools import product

import numpy as np

import retry173 as retry
import study173 as a


def direct(crops, references, labels):
    """Independent comparison using unit-vector distances, grouping tied labels."""
    choices = []
    for keep in (False, True):
        refs = np.stack([a.s.r.descriptor(im, keep) for im in references])
        calls = []
        for im in crops:
            query = a.s.r.descriptor(im, keep)
            d = np.sum((refs - query) ** 2, axis=1)
            winners = set(labels[d <= d.min() + 2e-10])
            calls.append(winners.pop() if len(winners) == 1 else 0)
        choices.append(np.array(calls))
    return np.where(choices[0] == choices[1], choices[0], 0)


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = a.photos()
        cls.marks = a.inventory()
        cls.query, cls.donors, cls.old, cls.added, cls.retry = retry.sweep(
            cls.pages, cls.marks
        )

    def test_split(self):
        self.assertEqual(
            Counter(r.page for r in self.marks), {29: 6, 30: 1, 39: 2, 40: 24}
        )
        self.assertEqual(len({r.name for r in self.marks}), 33)
        self.assertEqual(set(a.s.SHIFTS), set(product(range(-2, 3), repeat=2)))
        self.assertEqual(Counter(r.digit for r in self.query), {2: 8, 4: 9, 8: 9})
        self.assertEqual(
            {r.name for r in self.query if r.name.startswith("p")},
            {f"p{j}" for j in range(1, 25)} - {"p18", "p21"},
        )
        for donor in self.donors:
            with self.assertRaises(ValueError):
                a.read(self.pages, self.marks, donor)
        for r in self.marks:
            x, y, u, v = r.box
            self.assertGreater(self.pages[r.page][y:v, x:u].sum(), 0)

    def test_previous(self):
        baseline = a.f.read(self.pages[35], self.pages[40])
        self.assertEqual(len(baseline), 18)
        by_name = {r.name: v for r, v in zip(self.query, self.old, strict=True)}
        for j, v in baseline.items():
            np.testing.assert_array_equal(by_name[f"p{j + 1}"], v)
        self.assertEqual(a.counts(self.old), (170, 245, 195, 40))
        self.assertEqual(a.counts(by_name["p23"]), (0, 25, 0, 0))

    def test_ties_and_disagreement(self):
        data = np.array(
            [
                [[1, 1 - 5e-11, 0], [1, 0, 0], [0, 0, 1]],
                [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
            ]
        )
        np.testing.assert_array_equal(a.vote(data), [0, 0, 8])

    def test_center(self):
        center = list(a.s.SHIFTS).index((0, 0))
        for j, donor in enumerate(self.donors):
            rows = [r for r in self.marks if r.page != donor.page]
            common = [rows.index(r) for r in self.query]
            other = [r not in self.query for r in rows]
            run = a.read(self.pages, rows, donor)
            np.testing.assert_array_equal(
                run["add"][common], self.added[:, :, j, center]
            )
            np.testing.assert_array_equal(
                run["replace"][common], self.added[:, :, j, center]
            )
            crops = [
                a.s.views(self.pages[r.page], r.box, sh)[0][1]
                for r in rows
                for sh in a.s.SHIFTS
            ]
            refs = a.examples(self.pages, donor)
            manual = direct(crops, refs, np.array([2, 4, 8, 2]))
            np.testing.assert_array_equal(run["add"].ravel(), manual)
            substituted = a.b.o.z.multiple(crops, refs[1:], np.array([4, 8, 2]))
            np.testing.assert_array_equal(run["replace"].ravel(), substituted)
            self.assertTrue((run["add"][other] == 2).all())

    def test_retry(self):
        self.assertEqual(self.retry.shape, (26, 25, 7, 25))
        self.assertTrue(
            (self.retry[self.old != 0] == self.old[self.old != 0, None, None]).all()
        )
        np.testing.assert_array_equal(
            self.retry[self.old == 0], self.added[self.old == 0]
        )
        self.assertTrue((self.added[self.old == 2] == 2).all())
        target = [r.digit == 2 and r.name.startswith("p") for r in self.query]
        others = [r.digit != 2 for r in self.query]
        hits = (self.retry[target] == 2).sum(axis=(0, 1))
        false = (self.retry[others] == 2).sum(axis=(0, 1))
        stable = [
            d.name
            for j, d in enumerate(self.donors)
            if np.all((hits[j] == 150) & (false[j] == 0))
        ]
        self.assertEqual(stable, ["29.20a"])
        self.assertEqual(np.sum(false > 0), 16)

    def test_support(self):
        # Recompute every vote on deferred queries with individually shifted
        # references by distance. For each query, form both extreme settings.
        missed = [
            (self.query[i], a.s.SHIFTS[k])
            for i, k in zip(*np.where(self.old == 0), strict=True)
        ]
        crops = [a.s.views(self.pages[r.page], r.box, sh)[0][1] for r, sh in missed]
        votes = []
        for j in (1, 2, 3, 4, 5):
            r = self.donors[j]
            fixed = a.examples(self.pages, r)[:3]
            group = []
            for sh in a.s.SHIFTS:
                sample = a.s.x.tight(self.pages[29], r.box, sh)
                group.append(
                    direct(crops, fixed + [sample], np.array([2, 4, 8, 2])) == 2
                )
            votes.append(group)
        bounds = list(retry.support(self.query, self.donors, self.old, self.retry))
        lo = np.concatenate([low for _, low, _ in bounds])
        hi = np.concatenate([high for _, _, high in bounds])
        np.testing.assert_array_equal(lo, np.all(votes, axis=1).sum(axis=0))
        np.testing.assert_array_equal(hi, np.any(votes, axis=1).sum(axis=0))
        self.assertEqual(
            [(r.name, len(low), low.min(), high.max()) for r, low, high in bounds],
            [
                ("p5", 5, 3, 4),
                ("p17", 25, 2, 4),
                ("39.17d4", 5, 0, 1),
                ("39.17d8", 5, 0, 1),
            ],
        )


if __name__ == "__main__":
    unittest.main()
