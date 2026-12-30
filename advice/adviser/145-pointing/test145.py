"""Check positioning, paired scoring, and the complete fixed replay."""

import unittest
from itertools import product

import numpy as np

import compare145
import jitter145
import point145 as p
import triples145 as t


class Rules(unittest.TestCase):
    def test_body(self):
        a = np.zeros((100, 120), dtype=bool)
        a[35:40, 50:85] = True
        a[43:61, 57:74] = True
        a[40:60, 15:28] = True
        self.assertEqual(p.body(a, 60, 50), 65)
        a[43:61, 57:74] = False
        self.assertIsNone(p.body(a, 60, 50))
        a[45:56, 57:65] = True
        self.assertEqual(p.body(a, 60, 50), 60)

    def test_missing(self):
        sim = np.array([[0, 0, 3], [5, 2, 1], [9, 4, 3]])
        queries = [0, 1, 2]
        self.assertEqual(p.read(sim, queries, ["", "B", "A"]).tolist(), ["A", "B", "B"])
        self.assertFalse(p.read(sim, queries, ["", "", ""]).any())
        with self.assertRaises(ValueError):
            p.read(sim, queries, ["A"])

    def test_perturbations(self):
        scores = np.random.default_rng(5).integers(0, 10, size=(8, 5, 3))
        y = np.array(list("MMMSAAPS"))
        ok = np.arange(8) > 2
        a = np.array(list("MSA"))
        observed = jitter145.scores(scores, a, y, ok)
        expected = []
        for offsets in product(range(5), repeat=3):
            matrix = np.stack([scores[:, i, j] for j, i in enumerate(offsets)], axis=1)
            expected.append(int((ok & (a[matrix.argmax(1)] == y)).sum()))
        np.testing.assert_array_equal(observed, expected)

    def test_enumeration(self):
        rng = np.random.default_rng(145)
        sim = rng.integers(0, 4, size=(9, 9))
        queries = np.array(list(product([0, 1, 2], [3, 4], [5, 6, 7, 8])))
        y = np.array(list("ABMAMSABS"))
        expected = [
            [
                i not in q and y[i] == y[max(q, key=lambda j: sim[i, j])]
                for i in range(9)
            ]
            for q in queries
        ]
        np.testing.assert_array_equal(t.correct(sim, queries, y), expected)
        m = {(a, b): sim if a == b else sim.T for a in p.MODES for b in p.MODES}
        rows = t.compare(m, queries, y, batch=7)
        self.assertEqual(len(rows), 17)
        for (a, b), scores in rows.items():
            np.testing.assert_array_equal(
                scores[:, 0] - scores[:, 1], scores[:, 3] - scores[:, 2]
            )
            np.testing.assert_array_equal(scores[:, 2], np.sum(expected, axis=1))
            if b[0] == b[1]:
                self.assertFalse(scores[:, :2].any())


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s, cls.y, cls.slots = p.c.diagrams()
        cls.sims = p.prepare(cls.s, cls.slots)
        cls.q, cls.ok = p.panel(cls.s, cls.slots, cls.sims)

    def test_coverage(self):
        q, y = self.q, self.y
        self.assertEqual(y[q].tolist(), list("MSA"))
        self.assertFalse(self.ok[q].any())
        self.assertEqual(int((np.isin(y, y[q]) & self.ok).sum()), 99)
        self.assertEqual(sum(self.ok), 147)
        self.assertFalse({a.page for a in self.s} & p.c.r.RESERVED)
        self.assertEqual([len(a) for a in p.c.stream.indexed(self.s)], [31, 68, 58])
        for r in ("c", "f"):
            self.assertEqual(
                p.c.archived_labels(self.slots, r)[q].tolist(), ["", "S", "A"]
            )

    def test_asymmetric_blocks(self):
        y, q = self.y, self.q
        for tables in self.sims.values():
            for (target, example), sim in tables.items():
                np.testing.assert_array_equal(sim, tables[example, target].T)
                pred = p.read(sim, q, y[q])
                np.testing.assert_array_equal(
                    t.correct(sim, np.array([q]), y)[0] & self.ok, (pred == y) & self.ok
                )
                np.testing.assert_array_equal(
                    pred, p.c.predict(sim, p.c.stream.indexed(self.s), y, q)[1]
                )
            # Example-only marks must leave all unqueried input positions unchanged.
            mixed = tables[t.ORIG].copy()
            mixed[:, q] = tables["offset", "mark"][:, q]
            np.testing.assert_array_equal(
                p.read(mixed, q, y[q]), p.read(tables["offset", "mark"], q, y[q])
            )

    def test_three_points_only(self):
        pages = p.placement.masks(self.s)

        def run(replies):
            return compare145.read_pointed(
                self.s, pages, self.q, [502, 553, 1705], replies
            )

        for a, n in [(list("MSA"), 86), (["", "S", "A"], 43), (["", "", ""], 0)]:
            self.assertEqual(int((self.ok & (run(a) == self.y)).sum()), n)
        with self.assertRaises(ValueError):
            run(["S", "M"])

    def test_scores(self):
        y, q = self.y, self.q
        for v, fixed, gallery in [
            ("full", [79, 75, 81, 85, 82, 81], [129, 138, 134, 148]),
            ("centre", [69, 62, 73, 92, 79, 86], [103, 121, 126, 150]),
        ]:
            sims = self.sims[v]
            cases = [
                t.ORIG,
                ("offset", "mark"),
                ("mark", "offset"),
                ("mark", "mark"),
                ("box", "box"),
                ("box", "mark"),
            ]
            self.assertEqual(
                [int((self.ok & (p.read(sims[k], q, y[q]) == y)).sum()) for k in cases],
                fixed,
            )
            self.assertEqual(
                [int((y[p.c.gallery(sims[m, m], self.s)] == y).sum()) for m in p.MODES],
                gallery,
            )


if __name__ == "__main__":
    unittest.main()
