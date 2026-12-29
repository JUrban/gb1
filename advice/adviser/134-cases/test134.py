"""Independent algebraic check, photo regression and tie controls."""

import unittest
from itertools import product

import numpy as np

from cases134 import (
    FORMS,
    FOUR,
    consequences,
    masked,
    options,
    read,
    row_choices,
    survivors,
)
from controls134 import ask, prefer_second
from score134 import hidden, locations, measurements, reference, rejected, stats


class Cases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stages = options()
        cls.sites = locations()
        cls.scores, cls.peak = measurements(cls.sites)
        cls.key = reference(cls.sites)
        cls.ref = cls.key[:44]

    def test_algebra(self):
        for a, b in product(FORMS, repeat=2):
            # Shared polarity can be satisfied by making M constant.
            # Two existentials can choose different objects.
            expected = set()
            if a[2] != b[2] and "v" in (a[0], b[0]):
                some = int("+" in (a[0], b[0]))
                expected.add(((a[1] ^ some, b[1] ^ some), some))
            self.assertEqual(consequences((a, b)), expected)
        for a in row_choices():
            for b in row_choices():
                self.assertEqual(len(survivors(a, b)), 6)
        self.assertEqual(rejected(self.sites, self.key), [False] * 4)

    def test_information(self):
        d = self.stages
        self.assertEqual(
            {k: len(v) for k, v in d.items()},
            {"local": 32768, "product": 512, "six": 512, "swap": 128, "M": 128},
        )
        np.testing.assert_array_equal(d["six"], d["product"])
        np.testing.assert_array_equal(d["M"], d["swap"])
        self.assertEqual(len(FOUR), 24)
        for group in (FOUR, d["swap"]):
            np.testing.assert_array_equal(group[::-1], 1 - group)
        blank = np.zeros_like(self.scores)
        self.assertTrue(np.all(masked(d["swap"], blank) == -1))
        self.assertEqual(
            stats(read(d["swap"], blank)[0], self.ref), (40, 20, 6, 12, 16, 12)
        )

    def test_photos(self):
        d, s, r = self.stages, self.scores, self.ref
        self.assertEqual(np.flatnonzero(s == 0).tolist(), [15])
        self.assertEqual(stats(s > 0, r), (32, 12, 1, 9, 13, 10))
        for v in d.values():
            pred, ties = read(v, s)
            self.assertEqual(ties, (1, 1, 1))
            self.assertEqual(stats(pred, r), (40, 18, 5, 14, 16, 10))
            self.assertEqual(np.flatnonzero(pred != r).tolist(), [3, 7, 33, 35])
            self.assertEqual(int(((s > 0) != pred).sum()), 12)
        for k, counts in (
            ("local", (4, 2, 6)),
            ("product", (10, 2, 0)),
            ("swap", (11, 1, 0)),
        ):
            self.assertEqual(hidden(masked(d[k], s), r[32:]), counts)
        moved = s.copy()
        moved[[38, 39, 42, 43]] = s[[42, 43, 38, 39]]
        self.assertEqual(stats(read(d["swap"], moved)[0], r)[0], 36)
        self.assertEqual(hidden(masked(d["swap"], moved), r[32:]), (8, 4, 0))

    def test_second_look(self):
        d = self.stages["swap"]
        ranked = sorted(ask(d, self.scores), key=lambda x: x[:2])
        self.assertEqual([idx for _, idx, _ in ranked[:2]], [33, 35])
        for margin, i, answers in ranked:
            self.assertGreaterEqual(margin, 0)
            self.assertEqual([int(a[i]) for a in answers], [0, 1])
        for i in range(17, 44, 4):
            self.assertEqual(prefer_second(self.peak, i, i + 2), self.ref[i + 2])
        paired = self.scores.copy()
        paired[17::2] = self.peak[17::2]
        self.assertEqual(stats(read(d, paired)[0], self.ref), (42, 20, 6, 14, 16, 12))
        paired[:16] = self.peak[:16]
        self.assertEqual(stats(read(d, paired)[0], self.ref), (40, 18, 5, 12, 16, 12))


if __name__ == "__main__":
    unittest.main()
