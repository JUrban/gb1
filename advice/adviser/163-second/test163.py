"""Check photo separation, count cutoffs, and the effect of each donor."""

import contextlib
import io
import unittest
from unittest.mock import patch

import numpy as np

import second163 as s

t, x = s.t, s.x


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = s.f.inputs()
        cls.old = [x.tight(cls.data[0][35], b, t.CENTER) for b in x.r.boxes()[:9]]
        cls.extra = s.folio_bank(cls.data[1])
        cls.rows = list(t.samples(cls.data))

    def test_separation(self):
        photos = self.data[1]
        new = {photos[p] for p in range(1, 10)}
        self.assertEqual(len(new), 5)
        self.assertTrue(new.isdisjoint(photos[p] for _, p, _, _ in self.rows))
        self.assertTrue(new.isdisjoint(ph for ph, *_ in self.data[2]))
        words = {t.count.word(a) for a in self.extra + self.old}
        self.assertEqual(len(words), 18)
        self.assertTrue(words.isdisjoint(t.count.word(a) for *_, a in self.rows))

    def test_cutoff_and_ties(self):
        for peak in (0.4, 0.8):
            cutoff = max(0.5, peak)
            p = np.array([peak] * 9 + [0.5, cutoff, np.nextafter(cutoff, 1)])
            with patch.object(t.count, "fit") as fit:
                fit.return_value.predict_proba.return_value = np.column_stack(
                    [1 - p, p]
                )
                _, observed = s.classify(self.old, self.extra, None, 166)
            self.assertEqual(t.count.SEED, 162)
            np.testing.assert_array_equal(observed[:, 3], [0, 0, 2])
            np.testing.assert_array_equal(observed[:, 0], [1, 1 + int(cutoff > 0.5), 2])

    def test_replay(self):
        held = [a for *_, a in self.rows]
        labels = np.asarray([y for _, _, y, _ in self.rows])
        book = s.f.folios(*self.data[:2], False)
        _, _, masks = s.f.trial(*self.data, book, t.CENTER, False, False)
        feats = np.stack([t.count.describe(a) for a in self.extra + held + masks])
        _, pred = s.classify(self.old, self.extra, feats, 162)
        orig = t.count.fit(self.old).predict(feats[9:])
        np.testing.assert_array_equal(pred[:, 0], orig)
        self.assertEqual(len(held), 135)
        for size, n in ((1, 43), (2, 48)):
            self.assertEqual((pred[:135, 0][labels == size] == 2).sum(), n)
        for keep, expected in [(False, [29, 81, 79.5, 87]), (True, [28, 90, 83.5, 91])]:
            _, page, _ = s.f.trial(*self.data, book, t.CENTER, False, keep)
            mat = np.column_stack([page["loop"], pred[-14:]])
            rows, gains, losses = s.alternatives(mat)
            with contextlib.redirect_stdout(io.StringIO()):
                previous = t.exhaustive(mat)
            np.testing.assert_array_equal(rows, previous)
            totals = rows.sum(axis=0)
            np.testing.assert_array_equal(totals[[0, 1, 2, -1]], expected)
            self.assertEqual(losses["definitions", 3], 6)
            self.assertEqual(gains["both", 4], 1 if keep else 6)
            self.assertEqual(losses["both", 11], 0.5)
            self.assertEqual(totals[4], 90.5 if keep else 86.5)
            np.testing.assert_array_equal(rows[:, 1], rows[:, 5])
            for i, method in enumerate(s.METHODS):
                delta = sum(gains[method, j] - losses[method, j] for j in range(14))
                self.assertAlmostEqual(delta, totals[i + 2] - totals[1])


if __name__ == "__main__":
    unittest.main()
