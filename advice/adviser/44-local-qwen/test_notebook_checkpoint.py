"""Synthetic identifiers and digests only."""
from unittest import TestCase

from notebook_checkpoint import initial_qwen, initial_1934, prefix, summary, order


class Prefix(TestCase):
    def test_roster(self):
        names = prefix(order())
        self.assertEqual(sum(map(len, names.values())), 644)
        self.assertEqual(names["astra-1927-v1"][-1], "A101")
        self.assertEqual(names["astra-1934-v1"][-1], "B063")
        self.assertEqual(names["q4-1934-v1-strict"][-1], "B051")
        self.assertFalse(any("context" in k for k in names))
        with self.assertRaises(ValueError):
            prefix(order()[:-1])

    def test_initial_scope(self):
        names = initial_1934(order())
        self.assertEqual(sum(map(len, names.values())), 317)
        self.assertEqual(len(names), 6)
        self.assertTrue(all("1927" not in k and "context" not in k for k in names))
        self.assertEqual(names["astra-1934-v1"], names["q4-1934-v1-strict"])
        self.assertEqual(names["a1c-1934-v1"][0], "settings")
        with self.assertRaises(ValueError):
            initial_1934(reversed(order()))

    def test_qwen_scope(self):
        names = initial_qwen(order())
        self.assertEqual(len(names), 8)
        self.assertEqual(sum(map(len, names.values())), 694)
        self.assertTrue(all(k.startswith(("a1c-", "q4-")) for k in names))
        self.assertEqual(names["a1c-1927-v1"][1:], names["q4-1927-v1-best"])
        self.assertEqual(names["q4-1927-v1-strict"][:2], ["A018", "A001"])
        self.assertEqual(names["q4-1934-v1"], names["q4-1934-v1-strict"])
        for bad in (order()[1:], reversed(order()), order()+["A001"]):
            with self.assertRaises(ValueError):
                initial_qwen(bad)

    def test_prefix_stability(self):
        units = {"run": ["A", "B"]}
        hashes = {"run/A": "a"*64, "run/B": "b"*64}
        recorded = summary(units, hashes)
        self.assertEqual(recorded, summary(units, {**hashes, "run/C": "c"*64}))
        self.assertNotEqual(recorded, summary({"run": ["B", "A"]}, hashes))
        self.assertNotEqual(recorded, summary(units, {**hashes, "run/B": "x"*64}))
        with self.assertRaises(ValueError):
            summary(units, {"run/A": "a"*64})
