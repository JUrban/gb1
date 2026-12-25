import unittest

import numpy as np

from phrase import component, series, windows
from proof import report, step
from search import locate, rank


class Inferences(unittest.TestCase):
    def test_paired(self):
        a, b, c, d = list(report().values())[-4:]
        self.assertEqual(a["conclusion"], b["conclusion"])
        self.assertEqual((a["accessories"], b["accessories"]), (["p", "q"], []))
        self.assertEqual(c["conclusion"], d["conclusion"])
        self.assertEqual((c["trivial_major"], d["trivial_major"]), (True, False))
        self.assertEqual((b["trivial_minors"], d["trivial_minors"]), (2, 2))

    def test_repeat(self):
        # r returns in one minor's antecedent.
        self.assertEqual(step(["a>r", "rb>s"], "rs>t", "abr>t")["accessories"], [])
        with self.assertRaises(ValueError):
            step(["a>r", "rb>s"], "rs>t", "ab>t")

    def test_caveat(self):
        self.assertTrue(step(["abc>a", "abc>b"], "ab>a", "abc>a")["trivial_major"])
        with self.assertRaises(ValueError):
            step(["abc>a", "abc>b"], "ab>r", "ab>r")

    def test_malformed(self):
        with self.assertRaises(ValueError):
            step(["a>t"], "b>u", "ab>u")
        with self.assertRaises(ValueError):
            step(["a>b"], "b>pr", "a>p")


def sign(p, r, c, x, t=1):
    return [p, r, t, c, x, 11, x + 10, 60]


class Images(unittest.TestCase):
    def setUp(self):
        # A two-row query, an out-of-order match and a decoy with a row break.
        self.keys = np.array(
            [
                sign(1, 1, 1, 30),
                sign(1, 1, 2, 45),
                sign(1, 2, 3, 32),
                sign(2, 1, 2, 40),
                sign(2, 1, 1, 50),
                sign(2, 1, 3, 20),
                sign(2, 1, 2, 30, 0),
                sign(3, 1, 3, 20),
                sign(3, 1, 4, 50),
                sign(3, 2, 5, 80),
                sign(4, 2, 7, 30),
                sign(4, 2, 8, 50),
                sign(4, 2, 9, 80),
            ]
        )
        self.x = np.eye(3)[[0, 1, 2, 1, 2, 0, 1, 0, 1, 2, 1, 2, 0]]

    def test_lookup(self):
        self.assertEqual(component(self.keys, (2, 1, 2)), 3)
        self.assertEqual(locate(self.keys, 0, (2, 1, 30)), 6)
        with self.assertRaises(ValueError):
            locate(self.keys, 1, (2, 1, 30))
        with self.assertRaises(ValueError):
            locate(np.vstack([self.keys, self.keys]), 1, (2, 1, 40))

    def test_sort(self):
        self.assertEqual(windows(self.keys, 1).tolist(), [[5, 3, 4], [10, 11, 12]])
        n = series(self.keys, self.x, [0, 1, 2], [5, 3, 4])
        self.assertEqual(n["rank"], 1)
        self.assertEqual([s for _, s in n["top5"]], [1, 0])
        with self.assertRaises(ValueError):
            series(self.keys, self.x, [1, 2, 3], [5, 3, 4])

    def test_one_page_out(self):
        q = {"a": (1, 1, 30), "b": (2, 1, 20)}
        one = rank(self.keys, self.x, 1, q)["a"]
        self.assertEqual(one["candidates"], 9)
        self.assertEqual(one["targets"]["b"]["rank"], 1)
        self.assertTrue(all(k[0] != 1 and k[2] == 1 for k in one["top"]))


if __name__ == "__main__":
    unittest.main()
