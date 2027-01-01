"""Check the experiment against direct digit distances and exhaustive enumeration."""

import unittest
from itertools import permutations, product

import numpy as np

import bias187 as bias
import inventory187 as inv


def direct(pair, one, two):
    descriptor = inv.loc.n.c.t.s.r.descriptor
    scores = []
    for keep in (False, True):
        refs = [descriptor(x, keep) for x in (one, two)]
        q = [descriptor(x, keep) for x in pair]
        scores.append(
            [
                sum(
                    1 - 0.5 * np.sum((a - b) ** 2)
                    for a, b in zip(q, choice, strict=True)
                )
                for choice in product(refs, repeat=2)
            ]
        )
    return np.array(scores)


def brute_force(values):
    """Build every tuple from scratch without using the assignment arrays."""
    full, repeated = [], []
    independent = tuple(values.mean(0).argmax(axis=1))
    for choice in product(range(4), repeat=4):
        if len(set(choice)) < 3:
            continue
        row = tuple(sum(view[i, j] for i, j in enumerate(choice)) for view in values)
        (full if len(set(choice)) == 4 else repeated).append(
            (sum(row) / 2, choice, *row)
        )
    full.sort(reverse=True)
    repeated.sort(reverse=True)
    flag = all(
        max(t[k] for t in repeated) > max(t[k] for t in full) + 1e-10 for k in (2, 3)
    )
    return inv.Reading(
        independent,
        full[0][1],
        repeated[0][1],
        repeated[0][0] - full[0][0],
        full[0][0] - full[1][0],
        flag,
    )


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boxes, cls.cuts, cls.one, cls.twos = inv.loc.inputs()
        cls.bank, cls.external = bias.inputs(cls.boxes, cls.cuts, cls.one, cls.twos)
        cls.cases = list(inv.cases(cls.boxes))
        cls.ids = [i for ids in inv.groups(cls.boxes).values() for i in ids]

    def test_sources(self):
        self.assertEqual(
            [self.boxes[i].bounds[0] for i in self.ids],
            [171, 396, 652, 881, 368, 588, 349, 599],
        )
        photos = inv.loc.ink.f.pages()
        self.assertEqual(len({photos[p] for p in (35, 40, 83, 86, 93)}), 5)
        self.assertEqual(len(self.cases), 34)
        self.assertEqual(
            [len(k) for k in (inv.ALL, inv.COMPLETE, inv.REPEAT)], [256, 24, 144]
        )
        for page in (83, 86):
            (base,) = [c for c in self.cases if c.page == page and c.slot is None]
            for i in range(4):
                swaps = [c for c in self.cases if c.page == page and c.slot == i]
                self.assertEqual(sorted(c.truth[i] for c in swaps), list(range(4)))
                for c in swaps:
                    self.assertEqual(len(set(c.ids)), 4)
                    self.assertNotEqual(self.boxes[c.donor].page, page)
                    self.assertEqual(c.ids[i], c.donor)
                    self.assertEqual(
                        [j for j in range(4) if base.ids[j] != c.ids[j]], [i]
                    )

    def check_reading(self, a, b):
        self.assertEqual(a[:3], b[:3])
        np.testing.assert_allclose(a[3:5], b[3:5], atol=1e-12)
        self.assertEqual(a.flag, b.flag)

    def test_distances_and_orders(self):
        for cut in inv.CUTS:
            bank = inv.scores(self.ids, self.cuts, self.one, self.twos, cut)
            for i in self.ids:
                pair = self.cuts[i][cut if cut in self.cuts[i] else 0]
                np.testing.assert_allclose(
                    bank[i],
                    direct(pair, self.one, self.twos[inv.loc.FIXED]),
                    atol=1e-12,
                    rtol=0,
                )
            for c, output in inv.trials(self.cases, bank).items():
                x = np.stack([bank[i] for i in c.ids], axis=1)
                self.check_reading(output, brute_force(x))
                for order in permutations(range(4)):
                    r = inv.read(x[:, order])
                    reorder = tuple(
                        tuple(pred[i] for i in order) for pred in output[:3]
                    )
                    self.check_reading(r, inv.Reading(*reorder, *output[3:]))

    def test_offsets(self):
        v = [
            direct(self.cuts[i][0], self.one, self.twos[inv.loc.FIXED])
            for i in self.bank
            if self.boxes[i].page == 93
        ]
        self.assertEqual(len(v), 2)
        np.testing.assert_allclose(self.external, sum(x[:, 3] - x[:, 0] for x in v) / 4)
        for c in self.cases:
            x = np.stack([self.bank[i] for i in c.ids], axis=1)
            r = inv.read(x)
            for offset in (self.external, bias.offset(x)):
                z = bias.adjust(x, offset)
                updated = inv.read(z)
                self.check_reading(updated, brute_force(z))
                self.assertEqual(r.complete, updated.complete)
                self.assertAlmostEqual(r.lead, updated.lead)

    def test_bounds(self):
        for c in self.cases:
            x = np.stack([self.bank[i] for i in c.ids], axis=1)
            for view, (lower, upper, neutral) in enumerate(bias.intervals(x)):
                lo, hi = lower[0], upper[0]
                for t in (lo - 0.001, lo, hi, hi + 0.001, (lo + hi) / 2):
                    z = bias.adjust(x, np.array([t, t]))[view]
                    full, repeat = {}, {}
                    for a in product(range(4), repeat=4):
                        if len(set(a)) >= 3:
                            group = full if len(set(a)) == 4 else repeat
                            group[inv.code(a)] = sum(z[i, j] for i, j in enumerate(a))
                    best = max(full.values())
                    self.assertEqual(
                        max(repeat.values()) <= best + 1e-10,
                        lo - 1e-10 <= t <= hi + 1e-10 and neutral[0] <= 1e-10,
                    )
                    self.assertAlmostEqual(repeat[neutral[1]] - best, neutral[0])
                    if t == lo:
                        self.assertAlmostEqual(repeat[lower[1]], best)
                    if t == hi:
                        self.assertAlmostEqual(repeat[upper[1]], best)

    def test_open_and_known_cases(self):
        r = inv.read(np.zeros((2, 4, 4)))
        self.assertEqual(r[:3], ((-1,) * 4,) * 3)
        self.assertFalse(r.flag)
        intact = np.eye(4)
        duplicate = intact[[0, 0, 2, 3]]
        self.assertFalse(inv.read(np.stack([intact, duplicate])).flag)
        r = inv.read(np.stack([duplicate, duplicate]))
        self.assertTrue(r.flag)
        self.assertEqual(r.complete, (-1, -1, 2, 3))
        self.assertEqual(r.repeat, (0, 0, 2, 3))
        self.assertEqual(inv.win(0.5e-10), 0.5)


if __name__ == "__main__":
    unittest.main()
