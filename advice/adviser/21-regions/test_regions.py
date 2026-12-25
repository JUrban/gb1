"""Small masks plus the frozen geometrical results. No reference or reader files."""

import json
import random
import unittest
from pathlib import Path

import numpy as np

from assess import evaluate
from locate import joint, longest, strokes, window


class Cases(unittest.TestCase):
    def test_longest(self):
        def exhaustive(a):
            def paths(y, x):
                if not 0 <= x < a.shape[1] or y >= a.shape[0] or not a[y, x]:
                    return 0
                return 1 + max(paths(y + 1, x + j) for j in [-1, 0, 1])

            return max(paths(y, x) for y, x in np.ndindex(a.shape))

        rng = np.random.default_rng(16)
        for _ in range(100):
            a = rng.random((8, 6)) < 0.5
            size = exhaustive(a)
            self.assertIsNone(longest(a, size + 1))
            left, top, right, bot = longest(a, 1)
            self.assertEqual(size, bot - top)
            self.assertEqual(size, exhaustive(a[top:bot, left:right]))

    def test_mask(self):
        a = np.zeros((160, 160), np.uint8)
        a[25, 22:112] = 1
        a[2:100, 1] = 1
        a[70:155, 127] = 1
        a[125, 10:21] = 1
        self.assertEqual(
            [(c["kind"], c["box"]) for c in strokes(a, 10)],
            [("h", [22, 25, 112, 26]), ("v", [127, 70, 128, 155])],
        )

    def test_voting(self):
        cue = [{"box": [10, 80, 40, 90]}]
        pairs = [{"box": [50, 100, 55, 120]}, {"box": [5, 30, 40, 69]}]
        votes = list(joint(cue, pairs, 10))
        self.assertEqual([v["box"] for v in votes], [[10, 80, 55, 120]])
        self.assertIsNone(window(votes, 100))
        self.assertEqual(window(votes, 400)["span"], [50, 150])

    def test_window(self):
        rng = random.Random(304)
        for _ in range(100):
            cues = []
            for _i in range(10):
                a, b = sorted(rng.sample(range(101), 2))
                cues.append({"box": [0, a, 9, b], "weight": rng.randint(1, 30)})

            def cost(i, cues=cues):
                return sum(
                    c["weight"]
                    for c in cues
                    if i <= c["box"][1] and c["box"][3] <= i + 25
                )

            opt = max(map(cost, range(76)))
            pick = window(cues, 100)
            if opt:
                lo, hi = pick["span"]
                self.assertEqual((hi - lo, pick["weight"], cost(lo)), (25, opt, opt))
            else:
                self.assertIsNone(pick)

    def test_saved(self):
        saved = json.loads(Path(__file__).with_name("results.json").read_text())
        regenerated = evaluate({int(p): r for p, r in saved["geometry"].items()})
        self.assertEqual(saved["extra"], regenerated["extra"])
        self.assertEqual(saved["development"], regenerated["development"])
        self.assertEqual(saved["extra"]["large"]["possible"], 5)


if __name__ == "__main__":
    unittest.main()
