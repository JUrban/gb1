"""Check the placements, old inventory and score changes by direct replay."""

import unittest

import numpy as np

import proof164 as p

a, t, x = p.a, p.t, p.x


class Checks(unittest.TestCase):
    def test_windows(self):
        # One discordant pixel of the vote grid per column, plus constant columns.
        grid = np.column_stack(
            (2 - np.eye(81, dtype=int), np.ones(81, int), np.full(81, 2))
        )
        for dx, dy in a.SHIFTS:
            obs = a.decisions(grid, (dx, dy))
            expected = []
            for u, v in a.GRID:
                d = 1 if (dx, dy) == (u, v) else 2
                passed = max(abs(u - dx), abs(v - dy)) <= 2
                expected.append(
                    [d, 2 if d == 2 else 0, 0 if passed else 2, 0 if passed else 2]
                )
            np.testing.assert_array_equal(obs, expected + [[1, 0, 1, 0], [2, 2, 2, 2]])


class DataChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.images, cls.bank = a.inputs()
        cls.data = a.s.f.inputs()
        cls.grid = a.predict(cls.bank, a.features(cls.rows, cls.images), 162)

    def test_samples(self):
        originals = list(t.samples(self.data))
        self.assertEqual((len(originals), len(self.rows)), (135, 171))
        for r, (group, page, d, mask) in zip(self.rows[:135], originals, strict=True):
            self.assertEqual(r[:3], (group, page, d))
            np.testing.assert_array_equal(a.crop(self.images, r, t.CENTER), mask)
        images = {t.count.word(a.crop(self.images, r, t.CENTER)) for r in self.rows}
        self.assertEqual(len(images), 171)
        self.assertTrue(images.isdisjoint(t.count.word(m) for m in self.bank))
        photos = x.f.pages()
        new = {photos[r.page] for r in self.rows if r.group == "new"}
        self.assertTrue(new.isdisjoint(photos[i] for i in [*range(1, 10), 35]))
        direct = a.decisions(self.grid, t.CENTER)[:135, 0]
        self.assertEqual((direct == 2).sum(), 34 + 48)

    def test_scores(self):
        data = self.data
        book = a.s.f.folios(*data[:2], False)
        for folios in (True, False):
            ids = p.source_ids(self.rows, folios)
            for shift in ((-2, 2), (0, 0), (2, -2)):
                for keep in (False, True):
                    s = p.scores(self.rows, self.images, ids, shift, keep)
                    if folios:
                        _, prior, _ = a.s.f.trial(*data, book, shift, False, keep)
                        expected = prior["loop"]
                    else:
                        old = x.r.scores(data[0][35], keep, shift)
                        expected = x.order(
                            old,
                            [
                                x.loop(x.tight(data[0][35], b, shift))
                                for b in x.r.boxes()[11:]
                            ],
                        )
                    np.testing.assert_allclose(s, expected, atol=1e-12, rtol=0)
                    choices = a.decisions(self.grid, shift)[ids]
                    mat = np.column_stack([s, choices])
                    rows, old_gains, old_losses = a.s.alternatives(mat)
                    brute = rows.sum(axis=0)
                    effect = p.effects(s, list(p.trials()))
                    exact, gain, loss, passed = p.apply(effect, choices)
                    for got, prior_counts in ((gain, old_gains), (loss, old_losses)):
                        previous = [
                            [prior_counts[name, j] for name in a.s.METHODS]
                            for j in range(14)
                        ]
                        np.testing.assert_allclose(got, previous)
                    np.testing.assert_allclose(exact, brute[1:])
                    self.assertAlmostEqual(effect[2].sum(), brute[0])
                    self.assertEqual(passed[0], 0)
                    if folios and shift == t.CENTER:
                        self.assertAlmostEqual(exact[1], 90.5 if keep else 86.5)


if __name__ == "__main__":
    unittest.main()
