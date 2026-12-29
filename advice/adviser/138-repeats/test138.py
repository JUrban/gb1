"""Check the search, split, absence accounting and actual photographic replay."""

import unittest
from collections import Counter
from itertools import product

import numpy as np

import read138 as r
from score138 import cases, tally
from shared138 import neighbors, with_bars


class Search(unittest.TestCase):
    def test_similarity(self):
        mask = np.random.default_rng(138).random((70, 90)) > 0.8
        a, b = (r.patch(mask, x, y) for x, y in [(40, 30), (47, 27)])
        direct = max(
            (a * np.pad(b, ((5, 5), (10, 10)))[i : i + 31, j : j + 45]).sum()
            for i, j in product(range(11), range(21))
        )
        self.assertEqual(round(direct * r.reader.SCALE), r.similarity([a], [b])[0, 0])
        self.assertEqual(r.similarity([b], [a])[0, 0], r.similarity([a], [b])[0, 0])
        self.assertEqual(r.similarity([a], [np.zeros_like(a)])[0, 0], 0)

    def test_copies(self):
        ops = {1: ">", 2: ">", 3: "+"}
        bank = {8: "A>B", 9: "C>D"}
        sim = np.zeros((6, 4))
        sim[::2, ::2] = [[10, 9], [8, 2], [12, 12]]
        self.assertEqual(
            r.copy_examples(ops, bank, sim, False), {1: "C>D", 2: "A>B", 3: None}
        )
        self.assertEqual(
            r.copy_examples(ops, bank, sim, True), {1: "A>B", 2: "A>B", 3: None}
        )

    def test_triangles_complete(self):
        def triangle(t):
            edges = {frozenset(t[i : i + 2]) for i in (0, 2, 4)}
            return (
                len(set(t)) == 3 and len(edges) == 3 and all(len(e) == 2 for e in edges)
            )

        expected = [t for t in product(range(4), repeat=6) if triangle(t)]
        np.testing.assert_array_equal(r.triangles(4), expected)
        with self.assertRaises(ValueError):
            r.triples(set(range(5)), {2: {0, 1}, 4: {2, 3}})

    def test_validity_and_fallback(self):
        scores = np.array([-4, -3, -6, -7, -5, 1])
        np.testing.assert_array_equal(r.settle(("M>P", "S>M", "S>P"), scores), [0] * 6)
        np.testing.assert_array_equal(
            r.settle(("M>P", "S>M", "+SP"), scores), scores > 0
        )

    def test_refusals_are_not_readings(self):
        key = {1: "A>B", 2: "A>B", 3: "A>B", 4: "+AB", 5: "+BA", 6: "+AB"}
        predicted = {1: "A>B", 2: "B>A", 3: None, 4: "+BA", 5: "+BA", 6: "B>A"}
        c = tally(key, Counter(["A>B", "B>A"]), predicted)
        self.assertEqual(
            [
                c[x]
                for x in (
                    "found",
                    "wrong_parallel",
                    "miss",
                    "correct_refusal",
                    "false_parallel",
                    "exact",
                    "retrieval",
                )
            ],
            [1, 1, 1, 2, 1, 2, 3],
        )

    def test_photo_guard(self):
        data = (
            [("x", 0), ("x", 1), ("y", 0), ("y", 1)],
            None,
            np.array([1, 1, 2, 2]),
            {},
            None,
        )
        with self.assertRaisesRegex(ValueError, "photo split"):
            r.fold(data, 1, {"x": ">"}, {"x": "S>M"})


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = list(cases())

    def test_reciprocal(self):
        self.assertEqual(len(self.runs), 2)
        (_, a, c, _, _), (_, b, d, _, _) = self.runs
        self.assertTrue(a.keys().isdisjoint(b))
        self.assertEqual(c, Counter(b.values()))
        self.assertEqual(d, Counter(a.values()))

    def test_reading(self):
        for (_, key, cat, preds, args), exact, ret, n in zip(
            self.runs,
            [(5, 7, 17, 20, 19), (5, 7, 12, 15, 18)],
            (21, 24),
            (9, 7),
            strict=True,
        ):
            self.assertEqual(len(args[-1]), n)
            self.assertEqual(
                tuple(tally(key, cat, p)["exact"] for p in preds.values()), exact
            )
            self.assertEqual(tally(key, cat, preds["proof"])["retrieval"], ret)
            self.assertFalse(Counter(filter(None, preds["once"].values())) - cat)
            self.assertTrue(all(s is None or s in cat for s in preds["reuse"].values()))

    def test_neighbors(self):
        totals = Counter()
        for _, key, cat, preds, args in self.runs:
            ops, alphabet, scores, bars, groups = args
            totals["bars"] += tally(key, cat, with_bars(preds["reuse"], bars))["exact"]
            idx = {k: i * 2 for i, k in enumerate(sorted(ops))}
            for role in (None, 2, 0):
                allowed, _ = neighbors(ops, alphabet, scores, groups, role)
                pred = r.compose(*args, restrictions=allowed)["proof"]
                totals[role] += tally(key, cat, pred)["exact"]
                # Corrupt one group's evidence. Its own restriction must be unchanged.
                changed = scores.copy()
                for k in groups[0]:
                    changed[idx[k] : idx[k] + 2] = 0
                other, _ = neighbors(ops, alphabet, changed, groups, role)
                np.testing.assert_array_equal(allowed[groups[0]], other[groups[0]])
        self.assertEqual(totals, {"bars": 25, None: 38, 2: 38, 0: 33})


if __name__ == "__main__":
    unittest.main()
