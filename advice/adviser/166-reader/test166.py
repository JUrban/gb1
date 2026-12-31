"""Cross-check shuffled crops, acceptance rules and independent row search."""

import os
import random
import unittest
from pathlib import Path

import numpy as np

import read166 as r
import score166 as s

p, n = s.p, s.n


def direct(matrix, ids, key, readings):
    ranked = [(g, sum(rows, ())) for g, rows in p.x.r.proposals(matrix[ids], "set")]
    first, second = ranked[0][1], ranked[1][1]
    j = next(i for i in range(p.WIDTH) if first[i] != second[i])

    def code(v):
        if v == 0:
            return None
        return "A" if v == first[j] else "B" if v == second[j] else "other"

    def rerank(label):
        ok = [row for row in ranked if label is None or code(row[1][j]) == label]
        if not ok or (len(ok) > 1 and ok[0][0] <= ok[1][0] + n.TOL):
            return first
        return ok[0][1]

    k = ids[j]
    d, f, t = readings[k]
    d2, f2, _ = readings[(k + 1) % len(readings)]
    same = code(d) if d == f else None
    labels = [
        None,
        code(d),
        code(f),
        code(t),
        same,
        code(d) if code(d) == code(f) else None,
        same if same in ("A", "B") else None,
        code(d2) if d2 == f2 else None,
        code(key[j]),
    ]
    return k, [rerank(label) == tuple(key) for label in labels]


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = Path(os.environ["RUN166"])
        cls.calls = s.load(cls.folder)
        cls.image = p.x.r.mask()

    def test_packet(self):
        cards = p.packet()
        self.assertEqual(r.digest(cards), s.INPUT)
        self.assertEqual(sorted(p.order()), list(range(350)))
        self.assertEqual(len(cards), 372)
        self.assertTrue(
            {r.digest([m]) for m in cards[:22]}.isdisjoint(
                r.digest([m]) for m in cards[22:]
            )
        )
        for i, m in zip(p.order(), cards[22:], strict=True):
            a, b = divmod(i, p.WIDTH)
            np.testing.assert_array_equal(
                m, p.x.tight(self.image, p.x.r.boxes()[11 + b], p.x.r.SHIFTS[a])
            )
            self.assertEqual(r.word(m), p.s.t.count.word(m))
            self.assertAlmostEqual(np.linalg.norm(r.vector(m)), 1.0)

    def test_ties_and_abstention(self):
        self.assertEqual(r.nearest(np.ones((11, 1)), np.ones(1)), r.PASS)
        self.assertIsNone(s.unique(np.ones(2), np.array([False, False])))
        self.assertIsNone(s.unique(np.ones(2), np.array([True, True])))
        calls = np.array([[9, 3, 0], [10, 10, 0]])
        for pair in ((1, 2), (2, 1)):
            self.assertEqual(s.answers(calls, 0, pair), (0, -1, -1, 0, 0, -1, 0, -1))
            self.assertEqual(s.answers(calls, 1, pair), (0, -1, -1, 0, -1, -1, 0, 0))

    def test_direct(self):
        rng = random.Random(234)
        for shift in ((0, 0), (-2, -2), (2, 0)):
            calls = self.calls[p.x.r.SHIFTS.index(shift)]
            for keep in (False, True):
                mat = n.scores(self.image, shift, keep)
                for _, ids, key, _ in n.cases():
                    scores = mat[ids, s.PAGES - 1].sum(axis=1)
                    slot, stats = s.trial(scores, calls, ids, key, rng)
                    src, exact = direct(mat, ids, key, calls)
                    self.assertEqual(slot, src)
                    np.testing.assert_array_equal(stats[:, 0], exact)

    def test_all_settings(self):
        self.assertTrue((n.p.REAL != np.roll(n.p.REAL, -1)).all())
        for _, ids, key, _ in n.cases():
            np.testing.assert_array_equal(n.p.REAL[ids], key)
        for keep, raw, perfect in ((False, 95.44, 99.60), (True, 96.56, 99.92)):
            out = s.results(self.image, self.calls, keep)
            for name, values in out.items():
                total = values.sum(axis=0)
                self.assertAlmostEqual(
                    total[0, 0], {"actual": 100, "intact": 92, "changed": raw}[name]
                )
                self.assertAlmostEqual(
                    total[-1, 0], perfect if name == "changed" else 100
                )
                self.assertFalse(total[:, 4].any())
                np.testing.assert_allclose(
                    total[:, 0], total[0, 0] + total[:, 1] - total[:, 2]
                )
                self.assertAlmostEqual(
                    total[6, 0], total[4, 0] - total[4, 6] + total[4, 7]
                )
            self.assertEqual(np.flatnonzero(out["changed"][:, 4, 2]).tolist(), [7])
            self.assertEqual(np.flatnonzero(out["intact"][:, 5, 2]).tolist(), [0])


if __name__ == "__main__":
    unittest.main()
