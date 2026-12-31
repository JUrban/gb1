"""Independent threshold propagation, shape checks and explicit reference draws."""

import unittest

import numpy as np
from scipy import ndimage as ndi

import contact179
import faint179 as f

# isort: split
from test178 import explicit

c = f.c


def score(text, photos, pool, mask):
    """Enumerate pairs, then weight each mark by its appearances in the trials."""
    four = pool.names.index("40.p2")
    calls = np.mean(
        [explicit(text, pool, b, mask)[:, four] for b in pool.banks], axis=0
    )
    scores = []
    for d in (2, 4):
        ix = [i for i, r in enumerate(text.marks) if r.digit == d and r.page != 89]
        assert len(ix) == 8
        by_trial = []
        for page in (3, 7, 17, 53, 66, 76, 79, 108):
            other = [i for i in ix if photos[text.marks[i].page] != photos[page]]
            by_trial.append(calls[other].mean(0))
        scores.append(np.mean(by_trial, axis=0))
    return 100 * np.r_[scores[0], scores[1][:3]]


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dark, cls.high = f.reference_page()
        cls.boxes = f.variants(cls.dark, cls.high)
        _, cls.text, cls.photos, cls.pool = c.inputs()
        cls.results = f.run(cls.text, cls.photos, cls.pool, cls.boxes)

    def test_masks(self):
        names = f.names_boxes()
        self.assertEqual(len(names), 8)
        self.assertEqual(len(self.results), 88)
        for key, (h, l) in f.SETTINGS.items():
            pixels = ndi.binary_propagation(
                self.dark > h * self.high,
                structure=np.ones((3, 3)),
                mask=self.dark > l * 0.55 * self.high,
            )
            for name, (x, y, u, v) in names.items():
                np.testing.assert_array_equal(
                    self.boxes[name][key] > 0, pixels[y:v, x:u]
                )
        for variants in self.boxes.values():
            old, new = variants["100%"], variants["75%"]
            self.assertTrue(np.all(old <= new))
            top = np.arange(len(old))[:, None] < len(old) // 2
            np.testing.assert_array_equal(variants["top"], np.where(top, new, old))
            np.testing.assert_array_equal(variants["bottom"], np.where(top, old, new))

    def test_views_and_votes(self):
        for (name, key), (center, _) in self.results.items():
            raw = self.boxes[name][key]
            h, w = raw.shape
            pad = max(h, w)
            reference = c.t.s.views(
                np.pad(raw, pad), (pad, pad, pad + w, pad + h), (0, 0)
            )[0][1]
            np.testing.assert_array_equal(c.t.s.trim(f.clean(raw)), reference)
            expected = score(self.text, self.photos, self.pool, reference)
            np.testing.assert_allclose(center, expected, atol=1e-10, rtol=0)

    def test_baseline_and_shifts(self):
        prior = [64.410, 22.049, 91.146, 25, 55.903, 30.382, 91.667, 3.472]
        actual = [self.results[k, "100%"][0][0] for k in self.boxes]
        np.testing.assert_allclose(actual, prior, atol=0.00051, rtol=0)
        for _, mean in self.results.values():
            np.testing.assert_allclose([mean[:3].sum(), mean[4:].sum()], 100)
            self.assertLessEqual(mean[3], mean[1] + 1e-9)
        for k in ("40.03a", "40.03b"):
            for key in ("75%", "100%"):
                mask = c.t.s.trim(f.clean(self.boxes[k][key]))
                # Treat every placement as the center once.
                scores = []
                for j in range(25):
                    rows = np.roll(np.arange(25), f.m.CENTER - j)
                    samples = [
                        self.text.samples[25 * i + a]
                        for i in range(len(self.text.marks))
                        for a in rows
                    ]
                    scores.append(
                        score(
                            c.Queries(self.text.marks, samples),
                            self.photos,
                            self.pool,
                            mask,
                        )
                    )
                np.testing.assert_allclose(
                    self.results[k, key][1], np.mean(scores, 0), atol=1e-10, rtol=0
                )

    def test_contact(self):
        # A disconnected bar lies one row above the box and then touches diagonally.
        image = np.zeros((22, 10), np.uint8)
        image[10, 1:9] = 255
        image[12:21, 5] = 255
        self.assertEqual(contact179.above(image, (0, 12, 10, 22)), (1, 0))
        image[11, 4] = 255
        self.assertEqual(contact179.above(image, (0, 12, 10, 22)), (1, 9))


if __name__ == "__main__":
    unittest.main()
