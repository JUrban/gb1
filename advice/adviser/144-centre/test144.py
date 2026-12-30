"""Small rule checks and paired replays from the original photographs."""

import unittest

import numpy as np

import centre144 as c
import check144
import place144 as p
from score144 import stats


class Rules(unittest.TestCase):
    def test_masks(self):
        x = np.stack((np.ones((31, 45)), np.zeros((31, 45))))
        a, b = (c.patch_view(x, m) for m in ("centre", "flanks"))
        np.testing.assert_allclose(np.linalg.norm(a, axis=(1, 2)), [1, 0])
        self.assertFalse((a * b).any())
        np.testing.assert_array_equal(a + b > 0, x > 0)
        self.assertEqual(np.count_nonzero(a[0, 0]), 21)
        self.assertTrue((a[0, 0, 12:33] > 0).all())

    def test_row_choice(self):
        block = np.array([[99, 8, 2], [8, 99, 1], [2, 1, 99]])
        old = np.array([0, 0, 2])
        self.assertEqual(c.ask(block, old, np.array([1, 1, 2]), False), (0, False))
        self.assertEqual(c.ask(block, old, np.array([1, 1, 2]), True), (2, False))
        self.assertEqual(c.ask(block, old, np.array([1, 1, 1]), True), (0, True))

    def test_unanswered(self):
        sim = np.ones((4, 4))
        order = [np.array([0, 1]), np.array([2, 3])]
        a, b = c.predict(sim, order, np.array(["", "X", "M", "Y"]), [0, 2])
        self.assertEqual(a.tolist(), ["", "", "M", "M"])
        self.assertEqual(b.tolist(), ["M"] * 4)

    def test_mass(self):
        m = np.zeros((50, 100), bool)
        self.assertEqual(p.adjust(m, 25, 25), 25)
        m[21:23, 3] = True
        m[39, 45] = True
        m[9, 20:40] = True
        m[:, 48] = True
        self.assertEqual(p.adjust(m, 25, 25), 17)
        self.assertEqual(p.adjust(m, 99, 49), 99)

    def test_gallery_and_tie(self):
        sites = [c.r.Site(k, 1, 1, 1, 1) for k in "aabc"]
        sim = np.ones((4, 4), int)
        sim[:2, :2] = 20
        self.assertEqual(c.gallery(sim, sites).tolist(), [2, 2, 0, 0])
        ok, rank = c.hard(sim, sites, np.array(list("ABAB")), np.array([0, 1, 1, 0]))
        self.assertTrue(ok.all())
        self.assertFalse(rank.any())


class Replay(unittest.TestCase):
    def test_located(self):
        s, y = c.r.inventory()
        pages = p.masks(s)
        xs = p.variants(s, pages, None)
        np.testing.assert_array_equal(
            xs["right_first"] + xs["left_first"], 2 * xs["original"]
        )
        np.testing.assert_array_equal(abs(xs["right_first"] - xs["original"]), 10)
        sims = p.matrices(s, pages, xs["original"])
        self.assertEqual(check144.scores(s, y, sims), [203, 102, 119, 131])
        order = c.stream.indexed(s)
        qs = c.policies(sims, s)["full", False][0]
        self.assertEqual(qs, c.stream.pass_once(sims["full"], y, order, "recurring")[0])
        other = c.stream.pass_once(sims["full"], y, order, "unfamiliar")[0]
        ok = c.keep(len(y), [qs, other])
        self.assertEqual(int(ok.sum()), 215)
        for name, expected, gallery, hard in [
            ("full", [93, 110, 24, 7], 151, 87),
            ("centre", [104, 126, 30, 8], 177, 148),
        ]:
            m = sims[name]
            preds = c.predict(m, order, y, qs)
            hidden = np.full_like(y, "?")
            hidden[qs] = y[qs]
            np.testing.assert_array_equal(preds, c.predict(m, order, hidden, qs))
            self.assertEqual(stats(y, ok, *preds), expected)
            self.assertEqual(int((y[c.gallery(m, s)] == y).sum()), gallery)
            eligible, rank = c.hard(m, s, y, c.typed_patterns(s))
            self.assertEqual(
                (int(eligible.sum()), int((eligible & (rank > 0)).sum())), (210, hard)
            )

    def test_diagrams(self):
        s, y, slots = c.diagrams()
        self.assertNotIn(("47.13d", 1), slots)
        self.assertEqual({a.page for a in s}, {47, 48, 49, 50, 51})
        self.assertEqual(len(set(slots)), 157)
        self.assertEqual(len(c.stream.indexed(s)), 3)
        with self.assertRaises(ValueError):
            p.marked(slots[:-1])
        pages = p.masks(s)
        xs = p.variants(s, pages, slots)
        self.assertEqual(int((abs(xs["original"] - xs["marked"]) > 10).sum()), 35)
        for mode, expected, fixed in [
            ("original", [129, 103], [79, 69]),
            ("mass", [138, 121], [82, 70]),
            ("marked", [148, 150], [85, 92]),
        ]:
            sims = p.matrices(s, pages, xs[mode])
            if mode == "original":
                rules = c.policies(sims, s)
                qs = rules["full", False][0]
                ok = c.keep(len(y), [q for q, _ in rules.values()])
                self.assertEqual(int(ok.sum()), 147)
                for reader in ("c", "f"):
                    ans = c.archived_labels(slots, reader)
                    self.assertEqual(ans[qs].tolist(), ["", "S", "A"])
            self.assertEqual(
                [int((y[c.gallery(m, s)] == y).sum()) for m in sims.values()], expected
            )
            self.assertEqual(
                [
                    stats(y, ok, *c.predict(m, c.stream.indexed(s), y, qs))[1]
                    for m in sims.values()
                ],
                fixed,
            )


if __name__ == "__main__":
    unittest.main()
