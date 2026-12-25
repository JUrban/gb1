"""Numerical gates for an optional prefix-speed experiment."""
import unittest
from prefix_trial import compare


def record(*values):
    return dict(seconds=1, calls=[dict(prefix_tokens=5, tokens=2, logp=v) for v in values])


class PrefixTest(unittest.TestCase):
    def test_registered_comparison(self):
        cold = {k: record(-1, -2) for k in ("synthetic", "0", "1")}
        warm = dict(cold, reverse0=record(-1, -2), reverse1=record(-1, -2))
        self.assertTrue(compare(cold, warm)["eligible"])
        self.assertFalse(compare(cold, dict(warm, reverse1=record(-1, -2.01)))["eligible"])
        warm.update({"0": record(-1.11, -2), "reverse0": record(-1.11, -2)})
        self.assertFalse(compare(cold, warm)["eligible"])

    def test_dimensions_and_rank_change(self):
        cold = {k: record(-1, -1.02) for k in ("synthetic", "0", "1")}
        warm = dict(cold, reverse0=record(-1, -1.02), reverse1=record(-1.04, -1.02))
        warm["1"] = warm["reverse1"]
        self.assertFalse(compare(cold, warm)["eligible"])
        warm["1"]["calls"][0]["tokens"] = 3
        with self.assertRaises(ValueError):
            compare(cold, warm)
