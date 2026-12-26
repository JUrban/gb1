"""Balanced effects, opposing moves, and qualification under exact boundaries."""
from itertools import product
import unittest

from position_eval import METHODS, PAIRS, contrast, decision


def row(*values):
    return dict(first=0, **dict(zip(METHODS, values)))


class Contrasts(unittest.TestCase):
    def test_all_patterns(self):
        for values in product(range(3), repeat=4):
            record = row(*values)
            numbers = contrast([record])
            f, t, b, r = [int(x != 0) for x in values]
            self.assertEqual(numbers["order_pp"], 50*(b+r-f-t))
            self.assertEqual(numbers["number_pp"], 50*(t+r-f-b))
            self.assertEqual(numbers["interaction_pp"], 100*(r-b-t+f))
            for key, (a, z) in PAIRS.items():
                pair = numbers["pairs"][key]
                self.assertEqual(pair["changed"], int(record[a] != record[z]))
                self.assertEqual(pair["other"], int({record[a], record[z]} == {1, 2}))

    def test_exact_ten(self):
        tied = [row(0, 0, 0, 0)] * 9
        number = [row(0, 1, 0, 1)]
        order = [row(0, 0, 1, 1)]
        self.assertEqual(contrast(number+tied)["larger"], "number")
        self.assertEqual(contrast(order+tied)["larger"], "order")
        self.assertIsNone(contrast(number+tied+tied)["larger"])
        self.assertIsNone(contrast(order+number)["larger"])
        self.assertIsNone(contrast([row(0, 1, 0, 0)])["larger"])
        self.assertIsNone(contrast([row(0, 0, 1, 0)])["larger"])

    def test_requires_both_panels_and_no_fallback(self):
        panels = {k: {"all": {"larger": "order"}, "usage": {"x": {"failed": 0}}}
                  for k in ("pilot", "fold0")}
        self.assertEqual(decision(panels), "order")
        panels["pilot"]["all"]["larger"] = "number"
        self.assertIsNone(decision(panels))
        panels["fold0"]["all"]["larger"] = "number"
        self.assertEqual(decision(panels), "number")
        panels["fold0"]["usage"]["x"]["failed"] = 1
        self.assertIsNone(decision(panels))
        with self.assertRaises(ValueError):
            decision({})
        with self.assertRaises(ValueError):
            contrast([dict(first=0, top=0)])


if __name__ == "__main__":
    unittest.main()
