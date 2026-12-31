"""Independent cavity measurement and checks against the earlier row search."""

import unittest
from collections import Counter
from itertools import product

import numpy as np
from scipy import ndimage

import question161 as q

f, x = q.f, q.x


def holes(a):
    """Flood-fill from the boundary with 4-connectivity, then label holes."""
    ink = a > 0
    labels, n = ndimage.label(ndimage.binary_fill_holes(ink) & ~ink)
    return [
        (len(cols), float(cols.mean()))
        for k in range(1, n + 1)
        for cols in [np.nonzero(labels == k)[1]]
        if len(cols) >= 4
    ]


class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = f.inputs()

    def test_split(self):
        _, photos, samples = self.data
        ids = f.pages(photos)
        self.assertEqual(len(ids), 22)
        self.assertEqual(len({photos[p] for p in ids}), 11)
        for p in ids[::2]:
            self.assertEqual(photos[p], photos[p + 1])
        self.assertEqual(len(samples), 29)
        # Removing the entire photograph of 40/41 from the samples by hand
        # should make no difference to the vectors used on those pages.
        filtered = [s for s in samples if s[0] != photos[40]]
        self.assertEqual(len(filtered), 18)
        direct = f.gallery(samples, photos, (0, 0), False)
        independent = f.gallery(filtered, photos, (0, 0), False)
        np.testing.assert_allclose(direct[photos[41]], independent[photos[41]])

    def test_loops(self):
        images, photos, _ = self.data
        for clean, small in product((False, True), repeat=2):
            book = f.folios(images, photos, clean)
            misses = Counter()
            for p, (im, b) in book.items():
                for sh in x.r.SHIFTS:
                    a = x.tight(im, b, sh)
                    if small:
                        a = f.resize(a)
                    cavities = holes(a)
                    guess = int(all(col < (a.shape[1] - 1) / 2 for _, col in cavities))
                    self.assertEqual(guess, x.loop(a))
                    if guess != p % 10:
                        misses[p] += 1
                    if sh == (0, 0) and p == 11:
                        self.assertEqual([n for n, _ in cavities], [6] if small else [])
            expected = Counter({101: 5})
            if small:
                expected[11] = 25
                if not clean:
                    expected[111] = 1
            self.assertEqual(misses, expected)

    def test_pages(self):
        images, photos, _ = self.data
        book = f.folios(images, photos, False)
        sums = Counter()
        for keep, sh in product((False, True), x.r.SHIFTS):
            _, scores, patches = f.trial(*self.data, book, sh, False, keep)
            s = scores["loop"]
            observations = f.study.observe(s, x.r.l.reference())
            sums.update(observations)
            t = np.column_stack((s, [q.ratio(a) for a in patches]))
            limit = q.threshold(images[35], sh)
            for ctrl in x.c.controls(t):
                ctrl[13] = ctrl[4]
                truth = q.BASE.copy()
                truth[13] = 10
                _, raw, width, proof, correct = q.answer(ctrl, truth, limit)
                self.assertEqual(
                    raw, int(x.c.verdict(ctrl[:, :11])[:2] == f.study.SWAPS[1])
                )
                self.assertEqual(proof, correct)
                sums["correct"] += correct
                sums["width"] += width
            if sh == (0, 0):
                counts = q.all_cases(t, limit)
                self.assertEqual([counts[i][0] for i in (False, True)], [68, 32])
                totals = counts[False][1] + counts[True][1]
                earlier = np.concatenate(list(x.c.audit(s).values()))
                self.assertAlmostEqual(totals[1], earlier[:, 1].sum())
                np.testing.assert_allclose(
                    totals, [28, 90, 82, 65, 91] if keep else [29, 81, 77.5, 65.5, 87]
                )
        fields = ["real", "false", "hit19", "hit22", "correct", "width"]
        self.assertEqual([sums[k] for k in fields], [50, 8, 96, 12, 98, 12])


if __name__ == "__main__":
    unittest.main()
