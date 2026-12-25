"""Small masks with all rejection types and strict row containment."""
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from audit import inside, reason, audit


class Assignment(unittest.TestCase):
    def test_reserved(self):
        for p in (25, 45, 64, 85, 91, 113):
            with self.assertRaises(ValueError):
                audit(dict(page=p))

    def test_containment(self):
        stats = np.array([[0, 0, 4, 10, 40], [12, 0, 4, 10, 40]])
        line = SimpleNamespace(x0=0, x1=16, y0=0, y1=10, cc=[0, 1])
        target = (4, 0, 8, 10, 80)
        self.assertEqual(inside(target, [line], stats), ([0], True))
        self.assertEqual(inside(target, [line, line], stats), ([0, 1], False))
        self.assertEqual(inside((3, 0, 7, 10), [line], stats), ([0], False))
        self.assertEqual(inside((3, 1, 7, 10), [line], stats), ([], False))
        stats[0, 4] = 29
        self.assertEqual(inside(target, [line], stats), ([0], False))

    def test_rejections(self):
        lab = np.zeros((50, 80), dtype=np.int32)
        ridge = np.zeros_like(lab)
        ridge[10, :20] = 1
        ridge[10, 35:45] = 2
        stats = [(0, 0, 0, 0, 0)]
        for i, (x, y, w, h) in enumerate([(0, 8, 10, 8), (0, 30, 8, 8), (40, 8, 4, 4),
                                          (70, 10, 10, 8), (21, 8, 6, 8)], 1):
            lab[y:y+h, x:x+w] = i
            stats.append((x, y, w, h, w*h))
        seg = dict(mask=lab>0, lab=lab, stats=np.array(stats), scale=3)
        with patch("audit.ridge_lines", return_value=(ridge, 2, None)), self.assertWarns(RuntimeWarning):
            expected = {2: "too_far", 3: "small_group", 4: "no_ridge"}
            self.assertEqual(reason(seg, range(1, 6), {1: 0, 5: 0}), expected)
            with self.assertRaises(ValueError):
                reason(seg, range(1, 6), {1: 0, 5: 1})
