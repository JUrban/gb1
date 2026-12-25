"""Fail closed at each threshold and compare directly against the wrong row."""
import unittest
from rival_control_eval import rule, paired, orders


class EvalTest(unittest.TestCase):
    def test_gate(self):
        def fixture(*runs):
            return dict(errors=188-sum(runs), saved_by_run=list(runs))
        orig = fixture(1, 0, 0, 2, 1, 0)
        self.assertTrue(rule(orig, fixture(0, 0, 0, 2, 0, 0))["qualified"])
        self.assertFalse(rule(orig, fixture(1, 0, 0, 1, 1, 0))["qualified"])
        self.assertFalse(rule(orig, fixture(-2, 1, 0, 2, 1, 0))["qualified"])
        self.assertFalse(rule(fixture(1, 0, 0, 2, 0, 0), fixture(0, 0, 0, 0, 0, 0))["qualified"])
        with self.assertRaises((ValueError, AssertionError)):
            rule(orig, dict(errors=188, saved_by_run=[1]*6))

    def test_matched_effect(self):
        rows = {k: {"words": ["aa"]} for k in range(5)}
        refs = {i: [w] for i, w in enumerate(("aa", "bb", "bb", "cc", "aa"))}
        rival = {k: dict(i=0, rival="bb") for k in rows}
        a, b = {0, 1, 3, 5}, {0, 2, 4}
        c = paired(rows, refs, rival, a, b)
        self.assertEqual(c, dict(wins=2, losses=1, tied=2, savings=1,
                                 same_changes=1, different_changes=5, different_scored=4))
        self.assertEqual(paired(rows, refs, rival, b, a)["savings"], -1)

    def test_new_order_pair(self):
        arms = ("image", "rotated")
        calls = [dict(page=3, row=0, index=2, condition=arm, reverse=r, answer="failed", call=None)
                 for arm in arms for r in (False, True)]
        chosen, totals = orders(calls, {(3, 0): {"i": 2}}, arms)
        self.assertFalse(chosen["rotated"])
        self.assertEqual(totals["rotated"]["incomplete"], 1)
        with self.assertRaises((ValueError, AssertionError)):
            orders(calls, {(3, 0): {"i": 2}})
