"""Check geometry and enumerate reference pairs independently on the new text."""

import unittest
from itertools import product
from statistics import median

import numpy as np

import read176 as m
import shuffle176

# isort: split
import switch175

s, t, h = m.s, m.t, m.h


def measured(mask):
    """Use integer hundredths for band tests and nearest occupied row."""
    n = len(mask)
    rows = {100 * i + 50: np.flatnonzero(x) for i, x in enumerate(mask) if np.any(x)}

    def band(low, high):
        mid = (low + high) * n // 2
        return [y for y in rows if low * n <= y < high * n] or [
            min(rows, key=lambda y: (abs(y - mid), y))
        ]

    def edge(keys):
        return median(int(rows[y][-1]) for y in keys)

    bar = band(30, 80)
    return np.array(
        [
            (edge(band(20, 40)) - edge(band(75, 95))) / n,
            sum(y * len(rows[y]) ** 4 for y in bar)
            / (100 * n * sum(len(rows[y]) ** 4 for y in bar)),
        ]
    )


def direct(query, masks, labels, n, digit, source4=None):
    """Repeat a selection for each pair that yields it. Use squared distances for votes."""
    pairs = []
    for d in (2, 4, 8):
        feature = measured if d == 4 else s.measurements
        v = feature(source4 if d == 4 and source4 is not None else query)
        left = np.flatnonzero(labels[:n] == d)
        right = n + np.flatnonzero(labels[n:] == d)
        distance = {j: np.sum((feature(masks[j]) - v) ** 2) for j in [*left, *right]}
        selected = []
        for i, j in product(left, right):
            gap = distance[i] - distance[j]
            selected.extend([i, j] if abs(gap) <= 1e-10 else [i if gap < 0 else j] * 2)
        if selected[::2] == selected[1::2]:
            selected = selected[::2]
        pairs.append(np.array(selected))
    axes = np.ix_(*pairs)
    votes = []
    for keep in (False, True):
        target = t.s.r.descriptor(query, keep)
        dist = np.array(
            [np.sum((target - t.s.r.descriptor(x, keep)) ** 2) for x in masks]
        )
        x, y, z = (dist[idx] for idx in axes)
        votes.append(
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
    calls = np.where(votes[0] == votes[1], votes[0], 0)
    return [
        np.mean(calls == digit),
        np.mean((calls != 0) & (calls != digit)),
        np.mean(calls == 0),
        np.mean(calls == 4),
        np.mean(pairs[1] >= n),
    ]


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = m.inputs()
        cls.marks, cls.photos, cls.samples, cls.banks = data
        cls.tables = dict(m.run(*data))

    def test_groups(self):
        groups = dict(m.groups(self.marks))
        self.assertEqual(
            sorted(i for group in groups.values() for i in group), list(range(59))
        )
        text = groups["text 4"] + groups["text other"]
        self.assertEqual(len({self.photos[self.marks[i].page] for i in text}), 15)
        self.assertEqual(
            [sum(self.marks[i].digit == d for i in text) for d in (2, 4, 8)], [11, 8, 1]
        )
        for table in self.tables.values():
            self.assertEqual(table.shape, (59, 5, 25, 5))
            self.assertTrue(np.all((table >= -1e-10) & (table <= 1 + 1e-10)))
            np.testing.assert_allclose(table[:, :, :, :3].sum(-1), 1)
            np.testing.assert_allclose(table[:, -1, :, 4], 1)

    def test_bands(self):
        extra = np.zeros((10, 10))
        extra[1, 7] = extra[4, 3] = 1
        for x in [extra, *self.samples, *[r for refs, _ in self.banks for r in refs]]:
            np.testing.assert_allclose(h.features(x), measured(x), atol=1e-12)
        weights = h.selection(np.zeros((1, 2)), np.zeros((2, 2)), np.zeros((3, 2)))
        np.testing.assert_allclose(weights[:, 0], [[1 / 4] * 2 + [1 / 6] * 3] * 3)
        with self.assertRaises(ValueError):
            h.features(np.zeros((2, 2)))

    def test_pairs(self):
        centers = self.samples[t.CENTER :: 25]
        for (refs, labels), table in zip(self.banks, self.tables.values(), strict=True):
            for i, q in enumerate(self.marks):
                if not q.name.startswith("text"):
                    continue
                ends = [
                    j
                    for j, x in enumerate(self.marks)
                    if x.name == "end"
                    and x.page not in (12, 48, 62)
                    and self.photos[x.page] != self.photos[q.page]
                ]
                masks = [centers[j] for j in ends] + list(refs)
                digits = np.r_[[self.marks[j].digit for j in ends], labels]
                actual = direct(centers[i], masks, digits, len(ends), q.digit)
                np.testing.assert_allclose(
                    table[i, 3, t.CENTER], actual, atol=1e-10, rtol=0
                )

    def test_shuffle(self):
        centers = self.samples[t.CENTER :: 25]
        tables = shuffle176.cross(self.marks, self.photos, self.samples, self.banks)
        for (refs, labels), (name, ix, x) in zip(self.banks, tables, strict=True):
            ii = np.arange(len(ix))
            np.testing.assert_allclose(
                x[ii, ii], self.tables[name][ix, 3, t.CENTER, :4], atol=1e-12, rtol=0
            )
            # One full cycle moves each choice of 4 to the preceding mark.
            for k, i in enumerate(ix):
                q = self.marks[i]
                ends = [
                    j
                    for j, r in enumerate(self.marks)
                    if r.name == "end"
                    and r.page not in t.FLAGGED
                    and self.photos[q.page] != self.photos[r.page]
                ]
                masks = [centers[j] for j in ends] + list(refs)
                digits = np.r_[[self.marks[j].digit for j in ends], labels]
                nxt = (k + 1) % len(ix)
                actual = direct(
                    centers[i], masks, digits, len(ends), q.digit, centers[ix[nxt]]
                )
                np.testing.assert_allclose(x[k, nxt], actual[:4], atol=1e-10, rtol=0)

    def test_previous(self):
        old = s.run(
            self.marks[:39],
            self.photos,
            self.samples[: 39 * 25],
            self.banks,
            choices=switch175.CHOICES[:2],
        )
        for bank, table in old:
            np.testing.assert_allclose(
                self.tables[bank][:39, [0, 4], :, :3],
                table[:, :, :, :3],
                atol=1e-12,
                rtol=0,
            )


if __name__ == "__main__":
    unittest.main()
