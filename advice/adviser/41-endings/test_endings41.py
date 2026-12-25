import unittest
from itertools import product

import numpy as np

from ceiling41 import cost, oracle, possible
from endings41 import compare, direction, folds_of, summarize, training
from marks41 import features, pairs


class TestEndings(unittest.TestCase):
    def test_features_fractional_bins(self):
        mask = np.zeros((4, 13), bool)
        mask[1:3] = 1
        a = features(mask)
        np.testing.assert_allclose(
            a[:80].reshape(16, 5), np.tile([0.25, 0.75, 0.5, 1, 0], (16, 1))
        )
        np.testing.assert_array_equal(a[-3:], [1, 13, 4])
        mask[:, -3:] = 1
        b = features(mask)
        np.testing.assert_allclose(b[40:80], a[40:80])
        self.assertGreater(b[37], a[37])
        self.assertGreater(b[80], 1)

    def test_hole(self):
        mask = np.ones((5, 20), bool)
        mask[1:4, 16:19] = False
        self.assertEqual(features(mask)[20:25].tolist(), [0, 1, 0.4, 2, 0.6])

    def test_membership(self):
        self.assertEqual(
            pairs(["ein", "eins", "eine", "eines", "as", "ass"], "s"),
            [("eine", "eines")],
        )
        with self.assertRaises(ValueError):
            folds_of([25])

    def test_training_excludes_both_folds_and_direct_overlaps(self):
        query = ("das", "dass")
        group = [query, ("dass", "dasss"), ("aaa", "aaas"), ("bbb", "bbbs")]
        idx = {"aaa": [0, 1], "aaas": [2, 3], "bbb": [4], "bbbs": [5]}
        self.assertEqual(
            training(group, query, idx, [0, 2, 3, 1, 1, 4], (0, 1)), [([1], [2])]
        )

    def test_equal_pair_weight(self):
        x = np.zeros((6, 83))
        x[:, 0] = [0, 1, 1, 1, 1, 0]
        w = direction(x, [([0], [1, 2, 3]), ([4], [5])])
        self.assertEqual(w[0], 0)
        self.assertEqual(w[80], 1)
        self.assertIsNone(direction(x, [([0], [1])]))

    def test_cross_page_and_training(self):
        group = [("foo", "foos"), ("bar", "bars"), ("baz", "bazs")]
        idx = {
            "foo": [0],
            "foos": [1, 2],
            "bar": [3],
            "bars": [4],
            "baz": [5],
            "bazs": [6],
        }
        x = np.zeros((7, 83))
        x[:, 0] = [0, 0, 1, 0, 2, 0, 3]

        def calc(folds):
            return compare(group, group[0], idx, [1, 1, 3, 4, 5, 6, 7], folds, x)

        v = calc([0, 0, 1, 2, 3, 3, 4])
        self.assertEqual(v["scored"], 1)
        self.assertEqual(v["score"]["right"], 1)
        self.assertEqual(v["score"]["left"], 0.5)
        self.assertEqual(v["tied"]["ratio"], 1)
        self.assertEqual(calc([0, 0, 1, 1, 3, 3, 4])["skipped"], 1)
        self.assertEqual(summarize([v])["right_vs_left"], [1, 0, 0])

    def test_oracle_versus_exhaustive(self):
        for ref in (["formeln", "einer"], ["eine"], [], ["einer", "formel", "eine"]):
            hyp = ["formel", "eine"]
            opts = [possible(w, "sner") for w in hyp]
            expected = min(
                oracle(ref, [[w] for w in path], False) for path in product(*opts)
            )
            self.assertEqual(cost(ref, hyp, "sner"), expected)
        self.assertEqual(cost(["eins"], ["ein"], "s"), 1)
        self.assertEqual(cost(["einen"], ["ein"], "en"), 1)
        self.assertEqual(cost(["formeln"], ["formel"], "n", set()), 1)
        self.assertEqual(cost(["formeln"], ["formel"], "n"), 0)
