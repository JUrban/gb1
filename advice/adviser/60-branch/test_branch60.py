import itertools
import json
import unittest
from pathlib import Path

import cv2
import numpy as np

import arm60
import opportunity60 as opp
from paired60 import report
from sheet60 import main_sign, sources
from transfer60 import difference, rank, silhouette, visual


def lev(a, b):
    if not a or not b:
        return len(a) + len(b)
    return min(lev(a[1:], b) + 1, lev(a, b[1:]) + 1, lev(a[1:], b[1:]) + (a[0] != b[0]))


class TestBranch(unittest.TestCase):
    def test_empty_and_tiny(self):
        self.assertIsNone(main_sign(np.zeros((10, 8)), 50))
        self.assertIsNone(main_sign(np.ones((4, 8)) * 255, 50))

    def test_old_cutoffs(self):
        path = Path(__file__).resolve().parents[1] / "59-argument" / "stroke.json"
        prev = json.loads(path.read_text())
        for name, (word, a) in zip(
            ("z8", "z9", "z_start", "zu1", "zu2"), sources(), strict=True
        ):
            for t in (35, 50, 65):
                _, x, y = main_sign(a, t)
                self.assertEqual([x, y], prev[name][str(t)])
                if t == 50:
                    self.assertEqual(word == "zunächst", x > 0.1385)
                    self.assertEqual(word == "zunächst", y > 0.107)

    def test_silhouette(self):
        mask = np.eye(9, dtype=bool)
        a = silhouette(mask)
        b = silhouette(mask[:, ::-1])
        self.assertAlmostEqual(float(a @ a), 1)
        self.assertGreater(difference(a, [("zu", b), ("zunächst", a)]), 0)
        self.assertAlmostEqual(
            difference(b, [("zu", a), ("zunächst", a), ("zu", a)]), 0
        )

    def test_same_page_exclusion_and_ties(self):
        rows = [
            (1, "zunächst", {"v": 0.5}),
            (2, "zunächst", {"v": 0.8}),
            (1, "zu", {"v": 0.9}),
            (3, "zu", {"v": 0.5}),
            (4, "zwei", {"v": 0.1}),
        ]
        got = rank(rows, "v")
        self.assertEqual((got["pairs"], got["points"], got["auc"]), (3, 1.5, 0.5))

    def test_duplicate_choice_and_coverage(self):
        with self.assertRaises(ValueError):
            visual([(1, "zu", None)], {"zu": [1], "other": [1]})
        with self.assertRaises(ValueError):
            visual([(1, "zu", None)], {"zu": []})
        self.assertEqual(sum(report()["changes"].values()), 8)

    def test_hole_and_arm(self):
        a = np.zeros((41, 31), np.uint8)
        cv2.rectangle(a, (4, 22), (16, 36), 1, 1)
        a[2:23, 16] = 1
        a[22, 16:25] = 1
        m = a.astype(bool)
        self.assertTrue(arm60.lower_hole(m))
        self.assertFalse(arm60.lower_hole(m[::-1]))
        self.assertIn("all", arm60.calls(m))
        self.assertNotIn("all", arm60.calls(m[:, ::-1]))
        self.assertIn("left", arm60.calls(m[:, ::-1]))
        m[22, 17:] = False
        self.assertNotIn("all", arm60.calls(m))

    def test_skeleton(self):
        m = np.zeros((20, 22), bool)
        m[2:18, 8:12] = True
        m[9:13, 10:21] = True
        z = arm60.thin(m)
        np.testing.assert_array_equal(z, arm60.thin(z))
        self.assertTrue(np.all(~z | m))
        self.assertEqual(len(list(arm60.tips(z))), 3)
        self.assertFalse(list(arm60.tips(np.eye(10, dtype=bool))))

    def test_ceiling(self):
        vocab = (*opp.PAIR, "heute")
        seq = [s for n in range(3) for s in itertools.product(vocab, repeat=n)]
        for a, b in itertools.product(seq, repeat=2):
            opts = [opp.PAIR if word in opp.PAIR else (word,) for word in b]
            self.assertEqual(
                opp.cost(a, b, opp.PAIR),
                min(lev(a, c) for c in itertools.product(*opts)),
            )
        d = opp.changes(["zu", "zunächst"], ["zu", "zu"])
        self.assertEqual((d["zu_better"], d["zu_worse"], d["pair_saved"]), (1, 1, 1))
