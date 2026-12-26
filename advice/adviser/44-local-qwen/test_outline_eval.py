from itertools import product
from unittest import TestCase
from outline_eval import ARMS, ORDERS, index, quality


class Lookup(TestCase):
    def test_blind_position(self):
        rows = [dict(address=f"{a}/{s}/{n:03}", pick="B" if s == "forward" else "A")
                for a, s, n in product(ARMS, ORDERS, (1, 2))]
        rows[0]["pick"] = "length"
        with self.assertRaises(ValueError):
            index(rows[:-1], 2)
        with self.assertRaises(ValueError):
            index(rows[:-1]+[rows[0]], 2)
        items = index(rows[::-1], 2)
        labels = {"earlier": ("dispute", "B"), "later": ("control", "A")}
        scores = quality(items, labels, ["later", "earlier"], dict(dispute=1, control=1))
        self.assertEqual(scores["control"]["both"]["matrix"][3][1], 1)
        self.assertEqual(scores["dispute"]["both"]["matrix"][0][0], 1)
        self.assertNotIn("advance", scores["dispute"]["both"])
        with self.assertRaises(ValueError):
            quality(items, labels, ["earlier", "earlier"], dict(dispute=1, control=1))
