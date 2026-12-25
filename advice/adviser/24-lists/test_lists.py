import unittest

import numpy as np

from lists import runs
from measure import compare, tally
from order import scores
from packet import bands, zone


class Lists(unittest.TestCase):
    def test_runs(self):
        st = np.array(
            [
                [100 - 2 * i, y, 7, 10]
                for i, y in enumerate([20, 38, 67, 81, 170, 181, 197, 210])
            ]
        )
        self.assertCountEqual(
            list(runs(st, 10, range(8))), [[0, 1, 2, 3], [4, 5, 6, 7]]
        )
        self.assertEqual(list(runs(st, 10, range(3))), [])

    def test_template_order(self):
        x = np.eye(6)[[4, 0, 1, 2, 3, 5]]
        self.assertEqual(scores(x)["start"], 1)
        self.assertEqual(scores(x)["ordered"], 1)
        self.assertEqual(scores(x[::-1])["free"], 1)
        self.assertLess(scores(x[::-1])["ordered"], 1)

    def test_overlap(self):
        group = [(5, y, 6, 9) for y in (22, 40, 78)]
        self.assertEqual(
            list(bands(group, (0, 10, 120, 105), 3)),
            [(0, 10, 120, 43), (0, 37, 120, 81), (0, 75, 120, 105)],
        )
        with self.assertRaises(ValueError):
            list(bands(group, (0, 10, 120, 85), 3))
        self.assertEqual(zone(420, 2240), "left")
        self.assertEqual(zone(495, 2240), "middle")
        self.assertEqual(zone(1360, 2240), "right")
        self.assertIsNone(zone(1020, 2550))

    def test_ties_and_missing(self):
        self.assertEqual(tally({"a": 0.65, "b": 0.65}, ["a"])["ap"], 0.5)
        self.assertIsNone(tally({"a": 0.7}, [])["ap"])
        self.assertIsNone(tally({"a": 0.4}, ["a"])["precision"])
        with self.assertRaises(ValueError):
            tally({}, ["a"])

    def test_saved(self):
        a, b = compare("27"), compare("29")
        self.assertEqual((a["pages"], a["gap_pages"], a["dot"]), (21, 13, 0))
        self.assertEqual(
            (a["ordered"]["hits"], a["ordered"]["accepted"], a["free"]["accepted"]),
            (3, 3, 9),
        )
        self.assertEqual((b["pages"], b["gap_pages"], b["dot"]), (119, 21, 0))
        self.assertEqual(b["ordered"]["false_alarms"], ["p034_0", "p049_0", "p040_0"])
        self.assertEqual((b["free"]["accepted"], b["free"]["positives"]), (25, 0))


if __name__ == "__main__":
    unittest.main()
