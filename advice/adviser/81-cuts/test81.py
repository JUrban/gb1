"""Checks against explicit relations, partitions, and donor identities."""

import unittest
from itertools import product

import cuts81 as c
import next81
from positions81 import CENTERS, TRANSFER
from signs81 import donors, window


class TestCuts(unittest.TestCase):
    def test_sources(self):
        self.assertEqual(
            c.inputs(), dict.fromkeys(("l14", "l15", "L75", "L76", "L77"), "xyxy")
        )
        self.assertEqual(c.read_code("((U(x) & V(y)) | (V(x) & U(x)))"), "xyxx")
        with self.assertRaises(ValueError):
            c.read_code("U(x) & V(y)")

    def test_single_edits(self):
        flips = [
            s
            for s in c.CODES
            if sum(x != y for x, y in zip(c.ORIGINAL, s, strict=True)) == 1
        ]
        self.assertEqual(set(flips), {"yyxy", "xxxy", "xyyy", "xyxx"})
        for s in flips:
            self.assertNotEqual(c.halfline(s, True), c.halfline(s, False))
        self.assertTrue(all(c.halfline(c.ORIGINAL, p) for p in (True, False)))

    def test_exact_sets(self):
        for n in range(1, 7):
            _, good = c.enumerate_maps(n, True)
            self.assertEqual(
                sum(vals == good["xyxy"] for vals in good.values()),
                16 if n == 1 else 12,
            )
        for n in range(1, 6):
            _, good = c.enumerate_maps(n, False)
            self.assertEqual(
                sum(vals == good["xyxy"] for vals in good.values()), 16 if n == 1 else 2
            )
        self.assertTrue(c.accepts((0, 0), "xyxy"))
        self.assertFalse(c.accepts((0, 0), "xyxx"))

    def test_explicit_relations(self):
        # Build both function conditions directly, independently of permutation generation.
        for n in range(1, 4):
            domain = set(range(n))
            pairs = list(product(range(n), repeat=2))
            found = set()
            for bits in product((False, True), repeat=n * n):
                rel = {p for p, bit in zip(pairs, bits, strict=True) if bit}
                if (
                    len(rel) != n
                    or {x for x, y in rel} != domain
                    or {y for x, y in rel} != domain
                ):
                    continue
                cuts = [
                    {i for i in domain if m & (1 << i)} for m in range(1, (1 << n) - 1)
                ]
                if all(any((x in u) != (y in u) for x, y in rel) for u in cuts):
                    found.add(tuple(dict(rel)[x] for x in range(n)))
            self.assertEqual(found, c.enumerate_maps(n, True)[1]["xyxy"])

    def test_page123(self):
        self.assertEqual(len(set(map(frozenset, next81.relation_pairs(1)))), 1)
        xy, yx, xx = next81.relation_pairs(2)
        self.assertEqual([len(xy), len(yx), len(xx), len(xy & yx)], [16, 16, 16, 8])
        self.assertIn((2, 2), xy - yx - xx)
        self.assertIn((2, 4), yx - xy - xx)
        self.assertIn((0, 2), xx - xy - yx)

    def test_donors(self):
        self.assertEqual(len(TRANSFER), 14)
        pool = set(donors(None, "x") + donors(None, "y"))
        self.assertEqual(len(pool), 17)
        for key, (_, _, label) in CENTERS.items():
            self.assertEqual(key in pool, label is not None)
            for c1 in "xy":
                other = donors(key[0], c1)
                self.assertTrue(other)
                self.assertTrue(all(k[0] != key[0] and k in pool for k in other))
        self.assertEqual(window((14, "d")), (1900, 2284, 1950, 2364))


if __name__ == "__main__":
    unittest.main()
