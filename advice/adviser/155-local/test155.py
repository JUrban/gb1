"""Tests for the controlled task and the follow-up on the same three photographs."""

import unittest
from collections import Counter

import numpy as np

import joint155 as j

d = j.d
r = j.r


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.images = r.ink.photos()
        cls.rows = list(r.trials(cls.images, 0))

    def test_layout(self):
        panels, key, rects, _, _, cases = r.inventory()
        self.assertEqual((len(panels), len(rects), len(cases)), (14, 43, 31))
        photos = r.h.f.pages()
        self.assertEqual(len({photos[p] for p in self.images}), 3)
        groups = r.ink.extract(self.images, rects, 0)
        refs = r.examples(panels, key, groups)
        for b in panels:
            self.assertEqual("".join(refs[b.address]), key[b.page, b.result][:-1])
            # A change to the current or facing leaf cannot affect external features.
            filtered = {
                o.address: refs[o.address]
                for o in panels
                if photos[o.page] != photos[b.page]
            }
            filtered[b.address] = dict.fromkeys(refs[b.address])
            a = r.external(b, panels, refs, photos)
            c = r.external(b, panels, filtered, photos)
            self.assertEqual(a is None, c is None)
            if a is not None:
                for k in a:
                    np.testing.assert_array_equal(a[k], c[k])

    def test_fragment(self):
        _, _, rects, *_ = r.inventory()
        groups = r.ink.extract(self.images, rects, 0)

        def pixels(row):
            k = (32, row)
            x, y = groups[k][-1] + np.array(rects[k][:2])[:, None]
            return set(zip(x, y, strict=True))

        self.assertEqual(len(pixels(11)), 73)
        self.assertEqual(len(pixels(10) & pixels(11)), 46)

    def test_masks(self):
        mask = np.zeros((70, 130), dtype=np.uint8)
        mask[10:40, 20:32] = 255
        mask[25:60, 40:50] = 255
        mask[30:50, 75:85] = 255
        mask[11:14, 60:65] = 255
        groups = r.ink.pieces(mask)
        self.assertEqual(len(groups), 3)
        for k in (1, 2, 3, 4):
            parts = r.ink.divide(groups, k)
            self.assertEqual(len(parts), k)
            self.assertEqual(sum(g.shape[1] for g in parts), 910)
            for g in parts:
                self.assertAlmostEqual(np.linalg.norm(r.ink.shape(g)), 1)
        self.assertIsNone(r.best(["abr"], [], {}, {}))
        self.assertEqual(r.length_pool(["ab", "abcd"], 2), ["ab"])

    def test_candidates(self):
        # Direct independent expansion. Only v is already used.
        raw, legal = r.candidates(["cdv"], "pquvw", "abcdpqw")
        self.assertEqual(len(raw), 189)
        self.assertEqual(len(legal), 16)
        self.assertIn("abu", legal)
        for s in raw:
            terms = set("pqu") - {s[-1]} | set("cd") | set(s[:-1])
            self.assertEqual(s in legal, terms == set("abcdpq"))
        self.assertFalse(any("ba" in s for s in raw))

    def test_single(self):
        self.assertEqual(r.summary(self.rows)["all"], (30, 5, 22, 27, 27, 18, 28, 21))
        self.assertEqual(r.summary(self.rows)["cross"], (23, 2, 18, 21, 21, 15, 22, 21))
        for _, _, category, target, count, _, _, choices, _ in self.rows:
            self.assertEqual(choices["full"] == target, count == len(target) - 1)
            if category == "gap":
                self.assertEqual(choices["full"], "abu")
        for dx, expected in [(-8, 27), (8, 26)]:
            self.assertEqual(r.summary(r.trials(self.images, dx))["all"][4], expected)

    def test_diagnostics(self):
        counts = Counter()
        for _, target, choices in d.diagnostics(self.images):
            counts.update(k for k, v in choices.items() if v == target)
        self.assertEqual(
            counts,
            {
                "independent": 27,
                "permutations": 27,
                "ordered": 27,
                "border": 25,
                "reviewed": 30,
            },
        )
        flags = [
            (loc, broken, wrong)
            for loc, broken, wrong, flag in d.alarms(self.rows, "both")
            if flag
        ]
        self.assertEqual({x for x, b, w in flags if b and w}, set(d.IGNORE))
        self.assertEqual(len(flags), 6)

    def test_joint(self):
        counts, errors, (novel, alerts, clean) = j.replay(self.images, 0)
        self.assertEqual(counts, (20, 24, 5, 9, 13, 10))
        self.assertEqual((len(novel), len(errors)), (15, 6))
        self.assertEqual(alerts, [(32, 11), (34, 1)])
        self.assertFalse(clean)
        counts, errors, (novel, alerts, clean) = j.replay(
            self.images, 0, prior=j.symmetric()
        )
        self.assertEqual(counts, (26, 27, 9, 10, 13, 10))
        self.assertEqual(set(errors), set(d.IGNORE))
        self.assertEqual(alerts, errors)
        self.assertEqual(len(novel), 14)
        self.assertFalse(clean)


if __name__ == "__main__":
    unittest.main()
