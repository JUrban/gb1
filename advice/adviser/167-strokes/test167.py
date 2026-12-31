"""Independent connected regions, row rankings and legacy comparisons."""

import unittest

import cv2
import numpy as np
from scipy import ndimage

import fraction167 as a
import inspect167 as extra
import strokes167 as s


def direct(image, box, shift):
    """Label the surrounding field with SciPy and count each region separately."""
    x, y, u, v = np.array(box) + np.tile(shift, 2)
    d = max(u - x, v - y)
    field = image[y - d : v + d, x - d : u + d]
    local = field[d:-d, d:-d]
    structure = np.ones((3, 3))
    labels, n = ndimage.label(local, structure)
    sizes = [np.count_nonzero(labels == i) for i in range(1, n + 1)]
    small = local.copy()
    for i, size in enumerate(sizes, 1):
        if 10 * size < max(sizes):
            small[labels == i] = 0
    labels, n = ndimage.label(field, structure)
    whole = np.zeros_like(field)
    for i in range(1, n + 1):
        pixels = labels == i
        if pixels[d:-d, d:-d].sum() > pixels.sum() / 2:
            whole[pixels] = 255
    skipped = not whole.any()
    crops = [
        local,
        small,
        local if skipped else whole[d:-d, d:-d],
        local if skipped else whole,
    ]
    return [
        s.x.tight(m, (0, 0, m.shape[1], m.shape[0]), (0, 0)) for m in crops
    ], skipped


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cv2.setNumThreads(1)
        cls.page = s.x.r.mask()
        cls.other = a.f.d.l.masks()

    def test_border_rules(self):
        im = np.zeros((40, 40), np.uint8)
        b = (12, 12, 22, 22)
        im[7:17, 13] = 255  # exactly half in the box
        views, empty = s.views(im, b, (0, 0))
        self.assertTrue(empty)
        np.testing.assert_equal(views[0], views[-1])
        im[10:20, 18:20] = 255
        im[20, 16] = 255
        views, empty = s.views(im, b, (0, 0))
        self.assertFalse(empty)
        self.assertEqual([np.count_nonzero(m) for m in views], [22, 21, 17, 21])
        with self.assertRaises(ValueError):
            s.rank(np.zeros((1, 14, 11)), np.arange(14))

    def test_masks(self):
        for image, boxes, total in [
            (self.page, s.x.r.boxes()[11:], 0),
            (self.other[40], a.targets(), 150),
        ]:
            skipped = 0
            for shift in s.SHIFTS:
                for box in boxes:
                    views, empty = s.views(image, box, shift)
                    ref, fallback = direct(image, box, shift)
                    self.assertEqual(empty, fallback)
                    skipped += empty
                    for x, y in zip(views, ref, strict=True):
                        np.testing.assert_array_equal(x, y)
            self.assertEqual(skipped, total)

    def test_proof(self):
        cases = list(s.n.cases())
        for _, ids, key, _ in cases:
            np.testing.assert_array_equal(s.n.p.REAL[ids], key)
        for shift in s.SHIFTS:
            pieces = extra.parts(self.page, 4, shift)
            self.assertEqual(
                sorted((area, 2 * inside > area) for inside, area in pieces),
                [(506, True), (2858, False)],
            )
        for shift in ((0, 0), (-2, -2), (2, 0)):
            queries, _ = s.queries(self.page, s.x.r.boxes()[11:], shift)
            for keep in (False, True):
                mats = s.matrices(self.page, shift, queries, keep)
                np.testing.assert_allclose(mats[0], s.n.scores(self.page, shift, keep))
                for _, ids, _, _ in cases:
                    expected = []
                    for mat in mats:
                        (winner,) = s.x.r.winners(mat[ids], "set")
                        expected.append(sum(winner, ()))
                    np.testing.assert_array_equal(s.rank(mats, ids), expected)
                for variant, (method, slot) in zip(
                    extra.restore(mats), ((3, 4), (1, 6)), strict=True
                ):
                    for j, row in enumerate(variant):
                        np.testing.assert_array_equal(
                            row, mats[0 if j == slot else method, j]
                        )

    def test_fraction_scores(self):
        self.assertEqual(len(a.CLEAR), 22)
        self.assertEqual(set(a.CLEAR), set(a.f.t.AGREED))
        self.assertNotEqual(s.x.f.pages()[39], s.x.f.pages()[40])
        variants, _ = s.queries(self.other[40], a.targets(), (0, 0))
        for keep in (False, True):
            bank = a.galleries(self.other[39], keep)
            scores = a.scores(variants, bank, keep)
            old = list(a.f.galleries(self.other, keep))
            legacy = np.stack([m[a.CLEAR, 1:] for _, m in old], axis=1)
            np.testing.assert_allclose(scores[0], legacy, atol=1e-12, rtol=0)
            # Reconstruct every gallery by digit name in 158's actual order.
            defs, _ = a.f.boxes()
            source = {
                key: a.f.d.feature(self.other[39], box, preserve=keep)
                for key, box in defs.items()
            }
            for k, group in enumerate(variants):
                top = s.features(group[:22], keep)
                bot = s.features(group[22:], keep)
                for g, (rows, _) in enumerate(old):
                    ref = {
                        i: source[row, i]
                        for row, i in zip(rows, a.f.DIGITS, strict=True)
                    }
                    expected = np.column_stack(
                        [
                            top @ ref[q.numerator] + bot @ ref[q.denominator]
                            for q in a.f.FRACTIONS[1:]
                        ]
                    )
                    np.testing.assert_allclose(
                        scores[k, :, g, :], expected, atol=1e-12, rtol=0
                    )


if __name__ == "__main__":
    unittest.main()
