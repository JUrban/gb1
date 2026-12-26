"""Synthetic controls and independent checks on the published counts."""

import json
import unittest
from itertools import combinations, product

import numpy as np

from address71 import rank, upstream
from geometry71 import HERE, exclusive, locations, overlap, plain, predict
from learn71 import Profile, merge
from replay71 import apply, runs
from score71 import crossings, placement, readings, target


def orders(n, m):
    for upper in combinations(range(n + m), n):
        i = j = 0
        order = []
        for k in range(n + m):
            if k in upper:
                order.append((0, i))
                i += 1
            else:
                order.append((1, j))
                j += 1
        yield order


def cost(path, p):
    at = {k: i for i, k in enumerate(path)}
    return sum(1 - v if at[1, j] < at[0, i] else v for (i, j), v in np.ndenumerate(p))


class Layout(unittest.TestCase):
    def test_containment(self):
        a = [20, 10, 30, 50]
        self.assertTrue(overlap(a, [0, 13, 10, 18]))
        self.assertTrue(overlap(a, [0, 45, 10, 55]))
        self.assertFalse(overlap(a, [0, 46, 10, 56]))

    def test_screen(self):
        a = np.ones(10)
        self.assertFalse(exclusive(a, a))
        self.assertFalse(exclusive(a, np.zeros(10)))
        self.assertTrue(exclusive(np.r_[a, np.zeros(9)], np.r_[np.zeros(9), a]))

    def test_mass(self):
        a = np.array([5, 0, 0, 0, 0, 8, 8, 8, 8])
        self.assertEqual(locations(a, 2, 8), [0, 6])
        self.assertEqual(locations(a, 2, 8, False), [5, 7])
        self.assertEqual(locations(a, 3, 8), [0, 5, 7])
        self.assertRaises(ValueError, locations, a * 0, 2, 8)

    def test_gap(self):
        a = np.array([1, 1, 0, 0, 0, 0, 1, 1])
        b = 1 - a
        prof = (a, b, 4)
        order = predict(prof, 2, 1)
        self.assertEqual(order, [(0, 0), (1, 0), (0, 1)])
        self.assertEqual(crossings(order), {(1, 0)})
        self.assertEqual(predict(None, 2, 1), plain(2, 1))
        self.assertEqual(predict((a, a, 4), 2, 1), plain(2, 1))
        self.assertEqual(predict(prof, 0, 1), plain(0, 1))
        # Irregular order inside a row cannot be fixed by crossing the boundary.
        self.assertEqual(target({2: "x", 0: "y"}, {1: "z"}), {(0, 0)})
        self.assertEqual(placement(prof, {0: "x", 2: "x"}, {1: "x"})["fixed"], 1)
        self.assertEqual(
            readings(prof, {"r": [["x", "x"], ["x"]]}, ["x"] * 3)["r_better"], 0
        )

    def test_centers(self):
        p = Profile(np.array([1, 0, 2]), np.array([2, 1, 4]), np.array([10, 300, 32]))
        self.assertEqual(p.center(), 7)
        self.assertEqual(p.center(0, 1), 5)
        self.assertEqual(p.center(2, 1), 8)

    def test_exhaustive(self):
        for n, m in [(0, 2), (2, 0), (1, 1), (2, 2), (3, 2), (2, 3)]:
            paths = list(orders(n, m))
            for vals in product([0.125, 0.5, 0.875], repeat=n * m):
                p = np.array(vals).reshape(n, m)
                best = merge(p)
                self.assertIn(best, paths)
                self.assertEqual(cost(best, p), min(cost(q, p) for q in paths))
            self.assertEqual(merge(np.full((n, m), 0.5)), plain(n, m))

    def test_rival_and_ties(self):
        lines = [{"lm_text": "ein wort"}, {"lm_text": "ein satz"}]
        ctx = "ein ⟦?⟧"
        self.assertEqual(rank(ctx, lines, 0), "tie")
        self.assertTrue(upstream.located(ctx, lines, 0))
        self.assertEqual(rank("satz", lines, 0), "zero")
        self.assertEqual(rank("ein satz", lines, 0), "below_best")

    def test_runs(self):
        self.assertEqual(
            list(runs([(1, 1), (1, 3), (1, 2), (1, 5), (2, 6)])),
            [[(1, 1), (1, 2), (1, 3)], [(1, 5)], [(2, 6)]],
        )
        words = [["a"], ["b"], ["c"]]
        swap = [(1, 0), (0, 0)]
        self.assertEqual(apply(words, {1: swap}), ["a", "c", "b"])
        self.assertRaises(ValueError, apply, words, {0: swap, 1: swap})

    def test_fold_sum(self):
        raw = json.loads((HERE / "learned.json").read_text())
        for result in raw.values():
            for name, value in result["counts"].items():
                self.assertEqual(
                    sum(f[name] for f in result["by_fold"].values()), value
                )
            gain = sum(a - b for a, b in result["moves"].values())
            self.assertEqual(
                gain, result["counts"]["physical"] - result["counts"]["learned"]
            )
            self.assertEqual(result["counts"]["boundaries"], 718)

    def test_replay(self):
        raw = json.loads((HERE / "replay.json").read_text())
        for method in ("fixed", "x", "xy"):
            changes = [v[method] for v in raw["final_moves"].values() if method in v]
            self.assertEqual(
                sum(a - b for a, b in changes),
                raw["counts"]["final_physical"] - raw["counts"]["final_" + method],
            )

    def test_reconstruct(self):
        raw = json.loads((HERE / "results.json").read_text())
        for split, known in [("other", False), ("known", True)]:
            group = raw["order"][split]
            rows = [
                v
                for k, v in raw["moved_or_displaced"].items()
                if (int(k.split(".")[0]) in (26, 42, 51)) == known
            ]
            self.assertEqual(sum(a[4] for a in rows), group["physical"])
            self.assertEqual(sum(a[5] for a in rows), group["merge"])
            self.assertEqual(
                group["physical"] - group["merge"],
                group["recovered"] - group["introduced"],
            )


if __name__ == "__main__":
    unittest.main()
