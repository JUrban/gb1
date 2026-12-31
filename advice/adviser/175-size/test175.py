"""Replay the method using explicit pairs and squared descriptor distances."""

import unittest
from itertools import product

import numpy as np
from scipy.ndimage import distance_transform_edt

import select175 as s
import switch175 as h

t = s.t


def direct(crop, masks, labels, ne, digit):
    """Enumerate every six-example draw, bypassing weights and the vote code."""
    z = np.stack([s.measurements(x) for x in masks])
    dist = np.sum((z - s.measurements(crop)) ** 2, axis=1)
    pairs = []
    for d in (2, 4, 8):
        e = np.flatnonzero(labels[:ne] == d)
        f = ne + np.flatnonzero(labels[ne:] == d)
        left, right = np.array(list(product(e, f))).T
        if np.any(abs(dist[left] - dist[right]) <= 1e-10):
            raise ValueError("expected no exact ties on the real combined metric")
        pairs.append(np.where(dist[left] < dist[right], left, right))
    # Repeat a selected reference once per pair that chose it.
    selection = np.ix_(*pairs)
    answers = []
    for keep in (False, True):
        q = t.s.r.descriptor(crop, keep)
        d = np.array([np.sum((t.s.r.descriptor(x, keep) - q) ** 2) for x in masks])
        x, y, z = (d[idx] for idx in selection)
        answers.append(
            np.select(
                [
                    x + 2e-10 < np.minimum(y, z),
                    y + 2e-10 < np.minimum(x, z),
                    z + 2e-10 < np.minimum(x, y),
                ],
                [2, 4, 8],
                default=0,
            )
        )
    calls = np.where(answers[0] == answers[1], answers[0], 0)
    right, skip = np.mean(calls == digit), np.mean(calls == 0)
    return [right, 1 - right - skip, skip, np.mean([np.mean(x < ne) for x in pairs])]


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = s.inputs()
        cls.marks, cls.photos, cls.samples, cls.banks = data
        cls.results = dict(s.run(*data))
        cls.switch = dict(s.run(*data, choices=h.CHOICES))

    def test_all_pairs(self):
        centers = self.samples[t.CENTER :: 25]
        for bank, (refs, labels) in zip(s.BANKS, self.banks, strict=True):
            for i, q in enumerate(self.marks):
                indices = [
                    j
                    for j, r in enumerate(self.marks)
                    if r.name == "end"
                    and r.page not in (12, 48, 62)
                    and self.photos[q.page] != self.photos[r.page]
                ]
                masks = [centers[j] for j in indices] + list(refs)
                digits = np.r_[[self.marks[j].digit for j in indices], labels]
                actual = direct(centers[i], masks, digits, len(indices), q.digit)
                np.testing.assert_allclose(
                    actual, self.results[bank][i, -1, t.CENTER], atol=1e-10
                )

    def test_thickness(self):
        for mask in self.samples + [x for refs, _ in self.banks for x in refs]:
            d = distance_transform_edt(np.pad(mask != 0, 1))
            expected = [mask.shape[1], mask.shape[0], 4 * d[d > 0].mean() - 2]
            np.testing.assert_allclose(
                np.exp(s.measurements(mask)), expected, rtol=1e-6
            )

    def test_coin_and_ties(self):
        # Every pair is tied. Endings and formulas have equal total mass.
        w = s.weights(np.zeros((1, 3)), np.zeros((3, 3)), np.zeros((2, 3)))
        for method in range(2, 6):
            np.testing.assert_allclose(w[method, 0], [1 / 6] * 3 + [1 / 4] * 2)
        for table in self.results.values():
            np.testing.assert_allclose(table[:, 2, :, 3], 0.5)
            np.testing.assert_allclose(table[:, :, :, :3].sum(axis=-1), 1)
            self.assertTrue(np.all(table >= -1e-10))

    def test_switch(self):
        for bank, x in self.switch.items():
            for k, j in [(0, -1), (3, 1)]:
                np.testing.assert_allclose(
                    x[:, k], self.results[bank][:, j], atol=1e-13
                )
            # In MFM and FMF each measured choice is used exactly once.
            np.testing.assert_allclose(
                x[:, 1, :, 3] + x[:, 2, :, 3], x[:, 0, :, 3], atol=1e-13
            )

    def test_replay(self):
        orig, alt = self.results.values()
        self.assertEqual(orig.shape, (39, 6, 25, 4))
        np.testing.assert_allclose(orig[:, 0], alt[:, 0], atol=1e-13)
        for rows, ends, subs in [
            (slice(0, 27), [18.672, 2.08, 6.248], [4, 13, 10]),
            (slice(27, None), [5.251, 3.344, 3.405], [10, 1, 1]),
        ]:
            totals = orig[rows, :2, t.CENTER, :3].sum(axis=0)
            np.testing.assert_allclose(totals, [ends, subs], atol=0.00051)
        self.assertEqual([sum(self.banks[1][1] == d) for d in (2, 4, 8)], [8, 9, 9])
        self.assertEqual(len({self.photos[r.page] for r in self.marks}), 29)


if __name__ == "__main__":
    unittest.main()
