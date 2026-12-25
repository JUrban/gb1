import json
import unittest
from pathlib import Path

import numpy as np

from ink_pairs import compare, describe_ink, fit_ranker
from match import ten


class Tests(unittest.TestCase):
    def test_api(self):
        def draw(x, y):
            a = np.zeros((96, 100), np.uint8)
            a[y : y + 9, x : x + 26] = 200
            return describe_ink(a)

        a, b, c = draw(5, 32), draw(8, 51), draw(10, 44)
        x = compare(a, [a, b, c])
        self.assertEqual(x.shape, (3, 57))
        np.testing.assert_allclose(x[0], 0)
        w = fit_ranker([x, x[::-1], x], [[1, 0, 0], [0, 0, 1], [0, 0, 0]])
        self.assertEqual((x @ w).argmax(), 0)
        self.assertEqual((x[::-1] @ w).argmax(), 2)
        with self.assertRaises(ValueError):
            fit_ranker([x], [[0, 0, 0]])
        self.assertIsNone(describe_ink(np.zeros((96, 99), np.uint8)))
        with self.assertRaises(ValueError):
            compare(a, [None])

    def test_ten(self):
        page = np.repeat(np.arange(4), 14)
        y = np.tile(np.arange(14), 4)
        d = np.random.default_rng(433).random((len(y), len(y)))
        tr = np.where(page != 3)[0]
        ids = ten(d, y, page, tr, np.arange(len(y)))
        self.assertTrue((page[ids] != 3).all())
        self.assertTrue((page[ids] != page[:, None]).all())
        for q, row in enumerate(ids):
            self.assertEqual(len(set(y[row])), 10)
            options = [(d[q, j], j) for j in tr if page[j] != page[q]]
            best = {}
            for _, j in sorted(options):
                best.setdefault(y[j], j)
            self.assertEqual(row.tolist(), list(best.values())[:10])

    def test_accounting(self):
        r = json.loads(Path(__file__).with_name("results.json").read_text())
        for group in r["folds"] + [
            r["all"],
            r["one_two"],
            r["unavailable"],
            r["three_plus"],
        ]:
            for x in group.values():
                if isinstance(x, dict):
                    self.assertEqual(
                        x["correct"], group["base"] + x["fixed"] - x["spoiled"]
                    )
                    self.assertLessEqual(x["correct"], group["in_ten"])
        self.assertEqual(
            r["all"]["pair"]["correct"], sum(z["pair"]["correct"] for z in r["folds"])
        )
        self.assertEqual(
            r["all"]["queries"],
            sum(r[k]["queries"] for k in ["unavailable", "one_two", "three_plus"]),
        )


if __name__ == "__main__":
    unittest.main()
