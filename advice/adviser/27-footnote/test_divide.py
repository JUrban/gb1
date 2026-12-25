import itertools
import json
import unittest
from pathlib import Path

import numpy as np

from divide import cluster, curve, horizontal, split


class TestSplit(unittest.TestCase):
    def test_curves(self):
        x = np.arange(128)
        y = 20 + np.rint(0.0009 * x * x).astype(int)
        a = np.zeros((90, len(x)), dtype=bool)
        a[y, x] = True
        a[5:85, 51:58] = True
        np.testing.assert_allclose(curve(a), y, atol=0.8)
        with self.assertRaises(ValueError):
            curve(np.zeros_like(a))

    def test_cluster(self):
        rng = np.random.default_rng(16)

        def cost(a, b):
            return sum(np.square(z - z.mean()).sum() for z in [a, b])

        for _ in range(100):
            z = rng.uniform(size=6)
            c = cluster(z)
            got = cost(z[z <= c], z[z > c])
            target = min(
                cost(z[b], z[~b])
                for b in map(np.array, itertools.product([False, True], repeat=len(z)))
                if b.any() and not b.all()
            )
            self.assertAlmostEqual(got, target)
        with self.assertRaises(ValueError):
            cluster([10, 10])

    def test_curved(self):
        raw = np.zeros((12, 8), int)
        raw[1, 0] = 1
        raw[5, 0] = 2
        raw[5, 7] = 3
        raw[9, 7] = 4
        top = np.linspace(0, 4, 8)
        upper, lower, _ = split(raw, [1, 2, 3, 4], top + 6, top)
        self.assertEqual(raw[upper].tolist(), [1, 3])
        self.assertEqual(raw[lower].tolist(), [2, 4])
        with self.assertRaises(ValueError):
            split(raw, [1, 2], top, top + 6)
        a, b, y = horizontal(raw > 0)
        np.testing.assert_array_equal(a | b, raw > 0)
        self.assertFalse((a & b).any())
        self.assertEqual(y, 3)

    def test_replay(self):
        d = json.loads(Path(__file__).with_name("results.json").read_text())["methods"]
        self.assertEqual(d["row10"]["lines"][1]["retained"], 1310)
        self.assertEqual(d["restore"]["lines"][0]["complete"], 12)
        self.assertEqual(d["both_restored"]["lines"], d["to_reader"]["lines"])
        for line in d["to_reader"]["lines"]:
            self.assertEqual(line["complete"], line["marks"])
            self.assertEqual(line["retained"], line["pixels"])
        self.assertEqual(d["to_reader"]["lines"][1]["unscored_ink"], 236)


if __name__ == "__main__":
    unittest.main()
