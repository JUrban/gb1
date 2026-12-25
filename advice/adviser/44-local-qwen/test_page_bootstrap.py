"""Keep unreferenced pages in the sampling frame and account for rejected samples."""
from unittest import TestCase

import fold1
from page_bootstrap import bootstrap


class Intervals(TestCase):
    def test_original(self):
        for d, n in [([1,-3,4], [13,20,7]), ([1]*24+[0], [1]*24+[0])]:
            self.assertEqual(bootstrap(d, n), (fold1.bootstrap(d, n), 0))

    def test_redraw(self):
        bounds, skipped = bootstrap([0,-1], [0,5])
        self.assertEqual(bounds, [-20, -20])
        self.assertGreater(skipped, 2500)
        self.assertEqual(bootstrap([0,-1], [0,5]), (bounds, skipped))

    def test_bad_support(self):
        for d, n in [([], []), ([0], [0]), ([1,1], [0,3]), ([1], [2,3]), ([1], [-1]), ([1], [True])]:
            with self.assertRaises(ValueError):
                bootstrap(d, n)
