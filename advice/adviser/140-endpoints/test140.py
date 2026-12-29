"""Controls for endpoint geometry, source independence and exact comparisons."""

import io
import unittest
from contextlib import redirect_stdout

import numpy as np

import check140 as c
import ends140 as e
import score140 as s


class Geometry(unittest.TestCase):
    def test_cut_creates_false_bar(self):
        mask = np.zeros((100, 200), np.uint8)
        mask[38:43, 10:190] = 1
        full, cut = e.measure(mask, [(100, 70)])[0]
        self.assertEqual(full, 0)
        self.assertGreater(cut, 0)
        mask[:] = 0
        mask[38:43, 78:122] = 1
        full, cut = e.measure(mask, [(100, 70)])[0]
        self.assertEqual(full, cut)
        self.assertGreater(full, 0.99)
        mask[40:72, 110] = 1
        self.assertFalse(e.measure(mask, [(100, 70)]).any())

    def test_boundaries(self):
        mask = np.zeros((140, 220), np.uint8)
        mask[25:27, :14] = 1
        mask[55:62, 100:190] = 1
        mask[99:101, 10:23] = 1
        mask[120:122, 20:111] = 1
        np.testing.assert_array_equal(e.boxes(mask)[:, 2], [14, 90])
        self.assertEqual(e.match(e.boxes(mask), 6, 30), 0)
        self.assertTrue(e.measure(mask, [(6, 55)])[0, 0] > 0)
        with self.assertRaises(ValueError):
            e.endpoints([(999, 0, 0)])

    def test_positive_only(self):
        scores = {e.BASE: np.array([1, -1, 5]), e.FULL: np.array([2, 2, 1])}
        out = c.support(scores, np.array([[0, 1], [1, 0], [1, 1]]))
        np.testing.assert_array_equal(out["positive"], [1, 2, 5])
        np.testing.assert_array_equal(out["max"], [2, 2, 5])


class Photos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = e.collect()
        cls.local = e.lists.options()["local"]

    def test_no_target_training(self):
        d = self.d
        np.testing.assert_array_equal(d.trials[e.BASE], e.lists.visual(d.table))
        for name, features in d.src.items():
            for photo in np.unique(d.photos):
                test = d.photos == photo
                corrupted = d.y.copy()
                corrupted[test] = 1 - corrupted[test]
                replay = e.reader.oof(features, corrupted, d.photos)
                np.testing.assert_array_equal(replay[test], d.scores[name][test])
        self.assertTrue(all(v[15] == 0 for v in d.trials.values()))
        self.assertEqual(d.slots[0], ("49.10", 0))

    def test_joint(self):
        d = self.d
        proofs = s.compile_proofs(d.skeleton, d.graph, d.slots)
        self.assertEqual(len(proofs), 21)
        self.assertEqual(sum(k in d.graph for k, _ in d.slots), 40)
        orig = s.joint(d.scores[e.BASE], proofs)
        plus = s.joint(d.scores[e.FULL], proofs)
        self.assertEqual(
            s.change(d.scores[e.BASE] > 0, d.scores[e.FULL] > 0, d.y), (2, 7)
        )
        self.assertEqual(s.change(orig, plus, d.y), (2, 0))
        self.assertEqual(
            [d.slots[i] for i in np.flatnonzero(orig != plus)],
            [("51.02b", 1), ("51.04b", 1)],
        )
        self.assertEqual(int((plus == d.y).sum()), 109)

    def test_ties(self):
        d = self.d
        ref = e.lists.reference(d.table)[:44]
        for name, worst in ((e.FULL, 44), (e.ENDS, 34)):
            pred, ties, low = c.summary(self.local, d.trials[name], ref)
            np.testing.assert_array_equal(pred, ref)
            self.assertEqual(worst, low)
            self.assertEqual(ties, (1, 1, 1) if name == e.FULL else (2, 2, 8))
        self.assertEqual(c.summary(self.local, np.zeros(44, dtype=int), ref)[2], 0)

    def test_hidden(self):
        d = self.d
        scores = d.scores | c.support(d.scores, d.extra)
        with redirect_stdout(io.StringIO()):
            truth, out = s.example_scores(d.slots, d.photos, scores)
        self.assertEqual(len(truth), 55)
        self.assertNotIn("51.11b", truth)
        self.assertNotIn("49.31a", truth)
        for name, expected in [
            (e.BASE, 38),
            (e.FULL, 38),
            ("positive", 40),
            ("max", 40),
        ]:
            self.assertEqual(
                sum(out[name][1][k] == v for k, v in truth.items()), expected
            )
        self.assertEqual(out["positive"][1]["51.12a"], "-ab")


if __name__ == "__main__":
    unittest.main()
