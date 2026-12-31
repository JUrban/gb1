"""Cross-check the hole criterion and rescore whole pages independently."""

import unittest
from itertools import product

import numpy as np

import page160 as study

x, r, c = study.x, study.r, study.c


def options():
    # Construct all distinct pages by deletion and insertion, independently of menu().
    pages = {c.BASE}
    for i, seq in enumerate(c.BASE):
        for old, new in product(seq, range(1, 12)):
            if new not in seq:
                row = tuple(sorted((set(seq) - {old}) | {new}))
                pages.add(c.BASE[:i] + (row,) + c.BASE[i + 1 :])
    return np.asarray([sum(p, ()) for p in sorted(pages)]) - 1


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.images = x.masks()
        cls.rows = x.marks()
        cls.photos = x.f.pages()
        cls.pool = options()
        cls.key = r.l.reference()

    def test_regions(self):
        m = np.ones((6, 10), np.uint8)
        self.assertEqual(x.loop(m), 1)
        m[1:3, 7:9] = 0
        m[0, 9] = 0  # diagonal does not connect to exterior
        self.assertEqual(x.loop(m), 0)
        self.assertEqual(x.loop(m[:, ::-1]), 1)
        self.assertEqual(x.loop(m[:, ::-1], False), 0)
        m[2, 7] = 1  # only three enclosed pixels
        self.assertEqual(x.loop(m), 1)
        m[2, 7] = m[0, 7] = 0
        self.assertEqual(x.loop(m), 1)

    def best(self, s):
        scores = s[np.arange(14), self.pool].sum(axis=1)
        self.assertEqual(int(np.sum(scores > scores.max() - 1e-10)), 1)
        return tuple(self.pool[scores.argmax()] + 1)

    def test_center(self):
        self.assertEqual(self.pool.shape, (101, 14))
        self.assertEqual(len(self.rows), 40)
        self.assertEqual(self.photos[38], self.photos[39])
        self.assertNotEqual(self.photos[38], self.photos[40])
        for keep in False, True:
            digits, methods, donors = x.evaluate(
                self.images, self.rows, self.photos, (0, 0), keep
            )
            singles = [(v, d) for (_, _, v), d in digits if v < 10]
            self.assertEqual(len(singles), 29)
            self.assertEqual(sum(d["cos"] == v for v, d in singles), 27 if keep else 28)
            self.assertEqual(sum(d["loop"] == v for v, d in singles), 25)
            for name in ("base", "loop", "cos"):
                s = methods[name]
                np.testing.assert_array_equal(s[:, :9], methods["base"][:, :9])
                np.testing.assert_array_equal(
                    np.sort(s[:, 9:]), np.sort(methods["base"][:, 9:])
                )
                self.assertEqual(self.best(s), sum(self.key, ()))
                audit = c.audit(s)
                counts = study.trials(s)
                np.testing.assert_allclose(counts[1], np.sum(audit[1], axis=0))
                np.testing.assert_allclose(
                    counts[1] + counts[2],
                    np.sum(np.concatenate(list(audit.values())), axis=0),
                )
                self.assertEqual(
                    counts[1][1] + counts[2][1],
                    (62 if keep else 63) if name == "base" else 96,
                )
            self.assertEqual(len(donors), 7)

    def test_shifts(self):
        totals = np.zeros(3, int)
        transfers = np.zeros((3, 2), int)
        for keep, shift in product((False, True), r.SHIFTS):
            _, methods, donors = x.evaluate(
                self.images, self.rows, self.photos, shift, keep
            )
            s = methods["loop"]
            self.assertEqual(self.best(s), sum(self.key, ()))
            for control in c.controls(s):
                for k, (dst, src) in enumerate(((0, 0), (4, 13), (13, 4))):
                    trial = control.copy()
                    trial[dst] = control[src]
                    want = list(c.ORDER)
                    want[dst] = c.ORDER[src]
                    totals[k] += int(self.best(trial) == tuple(want))
            for (p, _, _), vec in donors:
                for k, name in enumerate(("base", "loop", "cos")):
                    for ctrl in c.controls(methods[name]):
                        for j, idx in enumerate((13, 4)):
                            t = ctrl.copy()
                            t[idx] = vec[name]
                            target = list(c.ORDER)
                            target[idx] = 11
                            hit = self.best(t) == tuple(target)
                            if shift == (0, 0) and name == "loop":
                                self.assertTrue(hit)
                            if p != 35:
                                transfers[k, j] += int(hit)
        np.testing.assert_array_equal(totals, [92, 98, 94])
        np.testing.assert_array_equal(transfers, [[24, 316], [460, 490], [112, 122]])


if __name__ == "__main__":
    unittest.main()
