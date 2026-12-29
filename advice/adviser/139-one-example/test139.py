"""Check one-example transfer on the photographs and compare direct searches."""

import unittest
from collections import Counter

import numpy as np

import example139 as e
from score139 import evaluate, names
from stress139 import displaced, shifts, windows


class Transfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = list(e.photographs())

    def test_baseline(self):
        self.assertEqual([len(key) for _, d, key in self.data], [28, 29])
        for (_, d, key), n in zip(self.data, (19, 18), strict=True):
            base = d.initial()
            self.assertEqual(sum(base[k] == s for k, s in key.items()), n)
            self.assertEqual(d.teach(d.keys[0], None), base)
            self.assertEqual(d.rank("recurring", set()), [])

    def test_rank_by_direct_calculation(self):
        for _, d, _ in self.data:
            for policy in ("recurring", "outside"):
                sites = set(d.keys) if policy == "recurring" else d.outside
                self.assertEqual({k for k, v in d.rank(policy)}, sites)
                for k, v in d.rank(policy):
                    j = d.keys.index(k) * 2
                    total = sum(
                        max(0, max(d.sims[i, j], d.sims[i, j + 1]) - max(d.scores[i]))
                        for i in range(len(d.scores))
                        if d.keys[i // 2] in sites - {k}
                    )
                    self.assertEqual(v, total)

    def test_no_self_match(self):
        for _, d, key in self.data:
            saved = d.scores.copy()
            for i, k in enumerate(d.keys):
                alpha, new = d.expand(k, names(key[k]))
                for j, c in enumerate(alpha):
                    expected = (
                        d.scores[2 * i : 2 * i + 2, d.alphabet.index(c)]
                        if c in d.alphabet
                        else np.zeros(2)
                    )
                    np.testing.assert_array_equal(new[2 * i : 2 * i + 2, j], expected)
                if k in d.outside:
                    updated = d.teach(k, names(key[k]), True)
                    original = d.initial()
                    for addr in set(d.keys) - d.outside:
                        self.assertEqual(updated[addr], original[addr])
            np.testing.assert_array_equal(d.scores, saved)

    def test_addresses(self):
        (_, p, _), (_, q, _) = self.data
        self.assertNotIn("49.31a", e.addresses(p.ops))
        self.assertNotIn("51.08a", e.addresses(q.ops))
        for who in ("c", "f"):
            reply = e.responses(e.addresses(q.ops), who)
            self.assertEqual(reply["51.11b"], "AB")
            self.assertEqual(reply["51.12a"], "AB")
        with self.assertRaises(ValueError):
            e.responses({}, "x")

    def test_all_requests(self):
        for (_, d, key), dist in zip(
            self.data, ({0: 28}, {0: 25, 1: 3, 2: 1}), strict=True
        ):
            base = d.initial()
            results = [evaluate(d, key, base, k, names(key[k])) for k in d.keys]
            self.assertEqual(Counter(t.net for t in results), dist)
            self.assertTrue(all(not t.harms for t in results))
            for k, t in zip(d.keys, results, strict=True):
                self.assertNotIn(k, t.fixes)
                self.assertEqual(t.net, t.outside_binary_step)
                self.assertEqual(t.distant, t.net - int(k in {"51.08b", "51.11b"}))
                self.assertEqual(t.old, 0)
                self.assertEqual(
                    t.before + t.net,
                    sum(
                        key[j] == s
                        for j, s in d.teach(k, names(key[k])).items()
                        if k != j
                    ),
                )

    def test_winners(self):
        (_, p, key_p), (_, q, key_q) = self.data
        self.assertEqual(p.rank("recurring")[0][0], "49.31a")
        self.assertEqual(p.rank("recurring", set(e.addresses(p.ops)))[0][0], "49.28")
        self.assertEqual(evaluate(p, key_p, p.initial(), "49.31a", "SM").net, -4)
        self.assertEqual(q.rank("recurring")[0][0], "51.11b")
        self.assertEqual(q.rank("unfamiliar")[0][0], "51.12a")
        self.assertEqual(evaluate(q, key_q, q.initial(), "51.12a", "AB").net, 0)
        self.assertEqual(
            evaluate(q, key_q, q.initial(), "51.11b", "AB").fixes, ["51.08b", "51.12b"]
        )
        self.assertEqual(evaluate(q, key_q, q.initial(), "51.11b", "BA").net, 0)

    def test_crop_replay(self):
        coords, _, _ = e.r.reader.logic132.read()
        images = e.r.reader.ink132.images(coords)
        (_, p, key), (_, q, _) = self.data
        left = windows(p, coords, images, {})
        right = windows(q, coords, images, {})
        clean = displaced(q, right, left, key)
        np.testing.assert_array_equal(clean.scores, q.scores)
        np.testing.assert_array_equal(clean.sims, q.sims)
        offsets = shifts(p.keys + q.keys, 139000)
        self.assertEqual(offsets, shifts(q.keys + p.keys, 139000))
        self.assertTrue(all(-5 <= v <= 5 for pair in offsets.values() for v in pair))
        shifted = displaced(q, windows(q, coords, images, offsets), left, key)
        self.assertFalse(np.array_equal(shifted.scores, q.scores))
        np.testing.assert_array_equal(shifted.bars, q.bars)


if __name__ == "__main__":
    unittest.main()
