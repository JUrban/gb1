"""Reconstruct choices by hand and replay both gradient views by distance."""

import unittest
from itertools import combinations

import numpy as np

import changes183
import skips183 as s

# isort: split
import paired177


def replay(data, pool, two):
    """Hold the 2 fixed in both slots. Enumerate pairs of 8s across all shifts."""
    pool = pool._replace(endings={2: [two], 8: pool.endings[8]})
    truth = np.repeat([r.digit for r in data.marks], 25)
    result = []
    for masks, digits in pool.banks:
        eights = [x for x, d in zip(masks, digits, strict=True) if d == 8]
        bank = ([two, *eights], np.array([2] + [8] * len(eights)))
        rows = []
        for vote, d in zip(
            paired177.draws(data.samples, pool, bank), truth, strict=True
        ):
            events = (vote == d, (vote != 0) & (vote != d), vote == 0)
            rows.append(np.stack([v.mean((0, 2)) for v in events], axis=-1))
        result.append(rows)
    return np.mean(result, axis=0).reshape(len(data.marks), 25, 10, 3)


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train, cls.text, cls.photos, cls.pool = s.c.inputs()
        cls.refs = s.b.references(cls.pool)
        cls.fit = s.read(cls.train, cls.pool, list(cls.refs.values()))
        cls.test = s.read(cls.text, cls.pool, list(cls.refs.values()))
        cls.groups = s.targets(cls.text.marks, cls.test)

    def test_groups(self):
        a, b = ({self.photos[r.page] for r in d.marks} for d in (self.train, self.text))
        self.assertFalse(a & b)
        self.assertFalse((a | b) & {self.photos[p] for p in (35, 39, 40)})
        for key, pages, d in (
            ("101", [101], 4),
            ("rest", [5, 8, 50, 53, 79], 4),
            ("list", [3, 7, 17, 53, 66, 76, 79, 108], 2),
        ):
            ix = [
                i
                for i, r in enumerate(self.text.marks)
                if r.page in pages and r.digit == d
            ]
            np.testing.assert_allclose(self.groups[key], self.test[ix].mean(0))
        np.testing.assert_allclose(
            self.groups["4"], (self.groups["101"] + 3 * self.groups["rest"]) / 4
        )

    def test_calibration(self):
        for drop in (False, True):
            w = (
                {11: 1 / 3, 47: 1 / 6, 99: 1 / 3}
                if not drop
                else {11: 1 / 2, 99: 1 / 2}
            )
            manual = sum(
                w.get(r.page, 0) * v[12]
                for r, v in zip(self.train.marks, self.fit, strict=True)
                if r.digit == 4
            )
            fit = s.calibration(self.train.marks, self.photos, self.fit, drop)
            np.testing.assert_allclose(fit, manual, atol=1e-12, rtol=0)
            for keep in (
                np.arange(8),
                np.delete(np.arange(8), list(self.refs).index("p17")),
            ):
                all4 = self.groups["4"][12][:, keep]
                predicted = s.apply(s.choices(fit[:, keep]), all4)
                for i, row in enumerate(manual[:, keep]):
                    skips = row[:, 2]
                    correct = row[:, 0]
                    sets = [
                        range(len(row)),
                        np.flatnonzero(skips < min(skips) + 1e-10),
                        np.flatnonzero(correct > max(correct) - 1e-10),
                    ]
                    for j, ids in enumerate(sets):
                        expected = np.mean([100 * all4[i, k] for k in ids], 0)
                        np.testing.assert_allclose(
                            predicted[j, i], expected, atol=1e-10, rtol=0
                        )

    def test_pairs(self):
        for drop in (False, True):
            fit = s.calibration(self.train.marks, self.photos, self.fit, drop)
            for target in self.groups.values():
                counts = s.pairs(fit, target[12])
                for j in range(10):
                    expected = [0] * 4
                    skips = fit[j, :, 2]
                    errors = target[12, j, :, 1]
                    for i, k in combinations(np.argsort(skips), 2):
                        if skips[k] - skips[i] <= 1e-10:
                            expected[3] += 1
                        elif abs(errors[k] - errors[i]) <= 1e-10:
                            expected[2] += 1
                        else:
                            expected[int(errors[i] > errors[k])] += 1
                    np.testing.assert_array_equal(counts[j], expected)

    def test_known_case(self):
        f = self.pool.names.index("40.p2")
        j = list(self.refs).index("p17")
        raw = self.fit[[r.page == 47 for r in self.train.marks], 12, f, j, 2]
        np.testing.assert_allclose(raw, [1, 1])
        np.testing.assert_allclose(self.groups["101"][12, f, j], [0, 0.5, 0.5])
        np.testing.assert_allclose(
            self.groups["list"][12, f, :, 0] * 100,
            [64.410, 22.049, 91.146, 25, 55.903, 30.382, 91.667, 3.472],
            atol=0.00051,
            rtol=0,
        )

    def test_transitions(self):
        marks, images = zip(*changes183.controls(self.train, self.text), strict=True)
        pos = list(self.refs).index("p17")
        tables = changes183.transitions(
            images, self.pool, list(self.refs.values()), pos
        )
        self.assertEqual([r.page for r in marks], [47, 47, 101, 101])

        def events(x):
            return np.stack([x[:, 0], x[:, 1] + x[:, 2], x[:, 3]], axis=-1)

        for r, table in zip(marks, tables, strict=True):
            data, rates = (
                (self.train, self.fit) if r.page == 47 else (self.text, self.test)
            )
            row = rates[data.marks.index(r), 12]
            expected = np.delete(row, pos, axis=1).mean(1)
            np.testing.assert_allclose(
                events(table.sum(2)), expected, atol=1e-10, rtol=0
            )
            np.testing.assert_allclose(
                events(table.sum(1)), row[:, pos], atol=1e-10, rtol=0
            )
            # A switch directly between 4 and 8 is impossible with those scores fixed.
            np.testing.assert_array_equal(table[:, [0, 2], [2, 0]], 0)

    def test_draws(self):
        for data, rates in ((self.train, self.fit), (self.text, self.test)):
            for j, two in enumerate(self.refs.values()):
                np.testing.assert_allclose(
                    rates[:, :, :, j], replay(data, self.pool, two), atol=1e-10, rtol=0
                )


if __name__ == "__main__":
    unittest.main()
