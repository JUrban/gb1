"""Synthetic masks and cross-page controls."""
import unittest
import numpy as np

from compare45 import describe, scores, winner, SHORT


class Sign(unittest.TestCase):
    def test_padding(self):
        image = np.zeros((29, 23), bool)
        image[1:19, 3:6] = True
        image[16:19, 3:16] = True
        base = describe(image)
        np.testing.assert_array_equal(base, describe(np.pad(image, ((1, 23), (17, 0)))))
        self.assertAlmostEqual(base @ base, 1)
        self.assertLess(base @ describe(image[::-1]), .95)
        with self.assertRaises(ValueError):
            describe(np.zeros_like(image))

    def test_exclude_query_page_from_every_class(self):
        bank = {k: [(1, np.array([1.])), (2, np.array([.5])), (3, np.array([.25])),
                    (4, np.array([.125]))] for k in SHORT}
        q = np.array([1.])
        self.assertEqual(scores(bank, q, 1), dict.fromkeys(SHORT, .375))
        self.assertEqual(scores(bank, q, 4), dict.fromkeys(SHORT, .75))
        self.assertEqual(winner(scores(bank, q, 1)), "auf")
