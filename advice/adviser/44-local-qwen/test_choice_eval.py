"""Artificial tied and untied word choices."""
from collections import Counter
import unittest
from unittest.mock import patch

import choice_eval as e


class Evaluation(unittest.TestCase):
    def test_require_agreement(self):
        a = dict(x="eins", y="zwei", z="drei")
        f = dict(x="vier", y="eins", z="drei")
        b = dict(x="vier", y="zwei", z="vier")
        self.assertEqual(e.combine(a, f, b), dict(a, x="vier"))
        with self.assertRaises(ValueError):
            e.combine(a, f, {})

    def test_eligibility_and_budget(self):
        opts = dict(first="alt", forward="neu", reverse="neu", both="neu")
        choices = {k: opts for k in range(6)}
        refs = {k: ("alt", "neu") for k in [0, 1, 2, 3, 4, 6]}
        usage = {a: Counter(output=5) for a in e.ARMS}
        with patch.dict(e.PANELS, {"mock": (None, 6, 6, 6, 0, 50)}):
            result = e.measure(choices, refs, usage, "mock")
            self.assertEqual(result["targets"]["same"], 6)
            self.assertEqual(result["scored_targets"]["switches"]["both"], 5)
            self.assertEqual(result["errors"]["both"], 1)
            self.assertTrue(result["qualified"])
            usage["forward"]["output"] += 1
            self.assertFalse(e.measure(choices, refs, usage, "mock")["qualified"])


if __name__ == "__main__":
    unittest.main()
