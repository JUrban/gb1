"""Check logical predictions, controls, image search and physical coordinates."""

import unittest
from itertools import combinations, permutations

import cv2
import numpy as np

from ink137 import overlap, photos, similarities
from proof137 import ROWS, STEPS, cut, legal, possible, previous, reference, reveal
from score137 import assign, matches
from search137 import evaluate, evidence, normalized, placement, predict, verify


class Logic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules, cls.start, cls.goal = previous()
        cls.rows = reference()
        cls.gold = tuple(cls.rules.index(cls.rows[k]) for k in ROWS)
        cls.pool = legal(cls.rules, cls.start, cls.goal)

    def test_labels(self):
        self.assertEqual(self.rows, reference("f"))
        self.assertEqual(self.rows[3], self.start)
        self.assertEqual(self.rows[17], self.goal)
        self.assertEqual(self.gold, (6, 3, 0, 1, 2, 5, 4))

    def test_cut(self):
        self.assertIsNone(cut(set("ab"), [("bc", "c")]))
        self.assertEqual(cut(set("ab"), [("bc", "a"), ("d", "b")]), set("bcd"))
        self.assertEqual(len(self.pool), 24)
        self.assertEqual(
            set(self.pool), {(6, 3, *p, 4) for p in permutations((0, 1, 2, 5))}
        )
        expected = tuple(frozenset(self.rows[r][0]) for r in STEPS)
        self.assertEqual(set(self.pool.values()), {expected})

    def test_sequential(self):
        serial = legal(self.rules, self.start, self.goal, True)
        self.assertEqual(len(serial), 60)
        self.assertEqual(len({v[2] for v in serial.values()}), 4)
        self.assertTrue(self.pool.items() <= serial.items())

    def test_uncertainty(self):
        for r, heads in ((13, {"k"}), (16, {"f"})):
            options = possible(self.rows, r)
            self.assertEqual(len(options), 6)
            self.assertEqual({b for _, b in options}, heads)
            self.assertIn(self.rows[r], options)
            self.assertEqual(possible(self.rows | {r: ("XY", "Z")}, r), options)

    def test_questions(self):
        for order in self.pool:
            self.assertEqual(reveal(self.pool, order), [(9, 6), (10, 2), (11, 1)])
            self.assertEqual(len(reveal(self.pool, order, range(7))), 5)


class Search(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = photos()

    def test_shared(self):
        table = overlap(self.pages[44])
        self.assertEqual({k for k, v in table.items() if v[3] > 0.9}, {3, 12, 15})
        self.assertGreater(table[15][3], 0.97)

    def test_crops(self):
        rules, _, _ = previous()
        rows = reference()
        gold = tuple(rules.index(rows[r]) for r in ROWS)
        scores = similarities(self.pages)
        for name, n in (("width", 3), ("left", 7), ("right", 6), ("both", 7)):
            self.assertEqual(matches(assign(scores[name]), gold), n)

    def test_correlation(self):
        im = np.zeros((20, 20), dtype=np.float64)
        im[10:, 10:] = np.random.default_rng(137).normal(size=(10, 10))
        template = im[12:15, 11:15]
        scores = normalized(
            im, template, cv2.integral2(im, sdepth=cv2.CV_64F, sqdepth=cv2.CV_64F)
        )
        self.assertEqual(scores[0, 0], -np.inf)
        self.assertAlmostEqual(scores[12, 11], 1)
        self.assertAlmostEqual(
            scores[14, 13],
            np.corrcoef(template.ravel(), im[14:17, 13:17].ravel())[0, 1],
        )

    def test_dynamic_program(self):
        a = np.random.default_rng(43).normal(size=(3, 10))
        for order in permutations(range(3)):
            val, loc = placement(a, order, gap=2)
            brute = max(
                (sum(a[k, t] for k, t in zip(order, ys, strict=True)), ys)
                for ys in combinations(range(10), 3)
                if min(np.diff(ys)) >= 2
            )
            self.assertAlmostEqual(val, brute[0])
            self.assertEqual(tuple(loc[list(order)]), brute[1])

    def test_entire_leaf(self):
        curves, loc = evidence(self.pages)
        pred = predict(curves)
        verify(self.pages, curves, loc, pred)
        for name, _, _, hits in evaluate(curves, loc, pred):
            wrong = {h[0] for h in hits if not h[-1]}
            self.assertEqual(wrong, {6, 13} if name == "independent" else set())


if __name__ == "__main__":
    unittest.main()
