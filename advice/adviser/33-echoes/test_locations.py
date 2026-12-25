import unittest

import numpy as np

from locations import locations, matched, pairs, winning


class Location(unittest.TestCase):
    def test_find(self):
        self.assertEqual(
            winning([0, 2, 1, 2], [1, 1, 2, 2], np.eye(3), 2), [(1, 1), (2, 2)]
        )
        with self.assertRaises(ValueError):
            winning([0], [1, 2], np.eye(3), 2)

    def test_centres(self):
        keys = np.array([[0, 0, 1, 0, 0, 0, 4], [0, 0, 1, 1, 5, 0, 7]])
        coords = locations(keys, [1, 0], {0: (0, 2), 1: (2, 7), 2: (5, 8)})
        self.assertEqual(coords, [{1, 2}, {1}])

    def test_correspondence(self):
        self.assertEqual(matched([4, 7], 8, [({4}, {9}), ({7}, {8})]), set())
        self.assertEqual(matched([4, 7], 8, [({4}, {8}), ({7}, {9})]), {0, 1})

    def test_all_occurrences(self):
        line = ["ab", "cdefg", "ab"]
        self.assertEqual(
            list(pairs(line, {1: "ab", 2: "cdefg", 4: "ab", 5: "cdefg"})),
            [(0, 1), (0, 4)],
        )
