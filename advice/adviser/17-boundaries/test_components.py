"""Tests for overlap, full ownership, clipping, and rows with no eligible component."""

import unittest
from types import SimpleNamespace

import cv2
import numpy as np

from complete import pools


class Components(unittest.TestCase):
    def setUp(self):
        image = np.zeros((10, 20), dtype="uint8")
        image[1, 2:12] = 1
        image[5, 4:14] = 1
        image[9, 7:17] = 1
        _, self.lab, self.stats, _ = cv2.connectedComponentsWithStats(image)
        self.row = SimpleNamespace(cc=[1, 2], y0=0, y1=9)

    def test_overlap(self):
        # The second contributes 6 of 10 pixels, the first 4 of 10.
        clipped, (cut, whole, both, retained) = pools(
            self.lab, self.stats, self.row, 8, 14
        )
        self.assertTrue(clipped)
        self.assertEqual(
            [x.sum() for x in (cut, whole, both, retained)], [6, 10, 10, 6]
        )

    def test_two_parts(self):
        clipped, (_, _, both, retained) = pools(self.lab, self.stats, self.row, 2, 14)
        self.assertFalse(clipped)
        self.assertEqual(both.sum(), 20)
        self.assertEqual(retained.sum(), 20)

    def test_too_little(self):
        clipped, (_, _, both, retained) = pools(self.lab, self.stats, self.row, 10, 14)
        self.assertFalse(clipped)
        self.assertIsNone(both)
        self.assertIsNone(retained)


if __name__ == "__main__":
    unittest.main()
