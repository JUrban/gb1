"""Small shape controls plus a replay of the 45 × 3 follow-up."""

import io
import unittest
from contextlib import redirect_stdout

import numpy as np

import score141 as s
import shift141 as shift
import trace141 as t
from check141 import long_lines

# isort: split
from joint133 import compile_proofs, joint


class Strokes(unittest.TestCase):
    def test_directions(self):
        for bank in (t.LINES, long_lines(1), long_lines(3)):
            for line in bank:
                np.testing.assert_array_equal(line, line[::-1, ::-1])
                frame = np.pad(line, 20)
                np.testing.assert_array_equal(frame, t.horizontal(frame, bank))
        with self.assertRaises(ValueError):
            t.kernel(0, 44, 1)

    def test_stem_and_wide_rule(self):
        points = {"P": (100, 70)}
        mask = np.zeros((120, 200), np.uint8)
        mask[38:43, 73:128] = 1
        mask[42:95, 99:105] = 1
        self.assertEqual(t.find(mask, points)[0]["P"][0], 0)
        opened = t.horizontal(mask, long_lines(3))
        match, labels, _ = t.find(opened, points)
        self.assertGreater(match["P"][0], 0.8)
        self.assertEqual(labels[40, 101], match["P"][1])
        self.assertEqual(labels[65, 101], 0)
        mask[38:43, 2:195] = 1
        self.assertEqual(
            t.find(t.horizontal(mask, long_lines(3)), points)[0]["P"][0], 0
        )

    def test_thickness(self):
        mask = np.zeros((90, 180), np.uint8)
        mask[40:42, 60:115] = 1
        self.assertTrue(t.horizontal(mask, long_lines(1)).any())
        self.assertFalse(t.horizontal(mask, long_lines(3)).any())

    def test_control(self):
        mask = np.zeros((120, 200), np.uint8)
        mask[28:33, 38:95] = 1
        mask[51:54, 83:121] = 1
        sites = {i: (i, 73) for i in range(0, 200, 5)}
        scores = t.find(mask, sites)[0]
        for k, (x, y) in sites.items():
            self.assertAlmostEqual(scores[k][0], t.e.match(t.e.boxes(mask), x, y))


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d, cls.values, cls.heights, cls.hits = t.collect(long_lines(3))

    def test_coverage(self):
        with redirect_stdout(io.StringIO()):
            s.audit(self.d, self.values, self.heights, self.hits)
        self.assertEqual((len(self.values), len(self.hits)), (157, 43))
        self.assertNotIn(("47.13d", 1), self.values)
        tall = [k for k, h in self.heights.items() if h > 20]
        self.assertEqual(len(tall), 26)
        np.testing.assert_array_equal(
            np.sum([self.hits[k] > 0 for k in tall], axis=0), [6, 23]
        )
        self.assertEqual(sum(v[1] > 0 for v in self.hits.values()), 39)
        for k in ("49.29d", "49.32"):
            self.assertEqual(self.hits[k, 1][0], 0)
            self.assertGreater(self.hits[k, 1][1], 0)
        self.assertEqual(self.values["49.29c", 1][1], 0)

    def test_graph(self):
        d = self.d
        proof = compile_proofs(d.skeleton, d.graph, d.slots)
        visual = d.scores[t.OPEN] > 0
        linked = joint(d.scores[t.OPEN], proof)
        self.assertEqual(shift.counts(visual, d.y, proof), (107, 50, 14))
        self.assertEqual(shift.counts(linked, d.y, proof), (113, 56, 20))
        self.assertEqual(
            [d.slots[i] for i in np.flatnonzero(linked != d.y)], [("51.12a", 1)]
        )
        y = t.e.lists.reference(d.table)[:44]
        pred, ties, worst = s.summary(t.e.lists.options()["local"], d.trials[t.OPEN], y)
        self.assertEqual((ties, worst), ((1, 1, 1), 44))
        np.testing.assert_array_equal(pred, y)

    def test_split(self):
        d = self.d
        for photo in np.unique(d.photos):
            test = d.photos == photo
            y = d.y.copy()
            y[test] = 1 - y[test]
            z = t.e.reader.oof(d.src[t.OPEN], y, d.photos)
            np.testing.assert_array_equal(z[test], d.scores[t.OPEN][test])

    def test_hidden(self):
        d = self.d
        with redirect_stdout(io.StringIO()):
            truth, out = s.example_scores(d.slots, d.photos, d.scores)
        self.assertEqual(len(truth), 55)
        self.assertFalse({"49.31a", "51.11b"} & set(truth))
        for name, n in ((t.e.BASE, 38), (t.POS, 40), (t.PLUS, 43), (t.OPEN, 44)):
            self.assertEqual(sum(out[name][1][k] == v for k, v in truth.items()), n)
        fixes = {k for k in truth if out[t.POS][1][k] != truth[k] == out[t.OPEN][1][k]}
        self.assertEqual(fixes, {"49.28", "49.29d", "49.30", "49.32"})


if __name__ == "__main__":
    unittest.main()
