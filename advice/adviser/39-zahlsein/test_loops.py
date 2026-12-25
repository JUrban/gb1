import unittest

import numpy as np

from loops import mapping, measure
from suffix39 import compare, select


class Strokes(unittest.TestCase):
    def test_tail(self):
        flat = np.zeros((8, 32), bool)
        flat[3:5, :] = 1
        self.assertEqual(measure(flat)["ratio"], 1)
        ring = flat.copy()
        ring[1:7, 26:] = 1
        ring[2:6, 27:31] = 0
        self.assertEqual(measure(ring)["hole_area"], 16)
        self.assertGreater(measure(ring)["ratio"], 1.12)
        with self.assertRaises(ValueError):
            measure(flat[:, :9])

    def test_location(self):
        k = np.array(
            [
                [1, 4, 1, 7, 5, 9, 25, 30],
                [1, 4, 1, 4, 12, 10, 75, 27],
                [1, 4, 1, 5, 1, 5, 12, 6],
            ]
        )
        self.assertEqual(select(range(3), k, 0, 45, True), 0)
        self.assertEqual(select(range(3), k, 0, 45, False), 1)
        self.assertIsNone(select(range(3), k, 0, 15, False))
        self.assertRaises(ValueError, mapping, np.vstack([k, k[1]]))

    def test_distinct_pages(self):
        self.assertIsNone(compare([(1, 2)], [(1, 0)])["auc"])
        score = compare([(1, 2), (2, 1)], [(1, 1), (3, 3)])
        self.assertEqual(score["pairs"], 3)
        self.assertEqual(score["auc"], 0.83333)
        self.assertEqual(score["false_positive"], 1)
