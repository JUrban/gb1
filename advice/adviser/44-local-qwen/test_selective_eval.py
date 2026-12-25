"""Check gross costs, paired page effects, support, controls and thresholds."""
from collections import Counter
import unittest

from selective_eval import CONTROLS, controls, qualify, total


class Mixture(unittest.TestCase):
    def test_baselines(self):
        groups = [(p, Counter(saved=d, generated=g, prompt=400)) for p, d, g in
                  [(2, 2, 150), (2, -2, 250), (3, 5, 600)]]
        costs = dict(forward=Counter(output=33, requests=2, prompt=300),
                     reverse=Counter(output=31, requests=2, prompt=300))
        ranks = {k: [0,1,2] for k in ("order_changes", *CONTROLS)}
        ranks["length"] = [0,2,1]
        d = total(groups, 2, ranks, costs, 10)
        self.assertEqual(d["full"]["errors"], 5)
        self.assertEqual(d["full"]["generated"], 1000)
        x, y = d["methods"]["order_changes"], d["methods"]["length"]
        self.assertEqual(x["short_calls"], 4)
        self.assertEqual(x["generated"], 464)
        self.assertEqual(x["prompt"], 1400)
        self.assertEqual(x["better_pages"]+x["worse_pages"], 0)
        self.assertEqual(x["uniform_at_least"], 3)
        self.assertEqual(y["generated"], 783)
        self.assertEqual(y["uniform_at_least"], 1)
        self.assertEqual(y["errors"], 3)
        self.assertFalse(controls(dict(pilot=d, fold0=d))["qualified"])

    def test_quota(self):
        trial = dict(errors=10, generated=65, saved=2)
        full = dict(errors=8, generated=100, saved=4)
        self.assertTrue(qualify(trial, full, 5, 2))
        self.assertFalse(qualify(trial, full, 4, 2))
        self.assertFalse(qualify(dict(trial, generated=66), full, 5, 2))
        self.assertFalse(qualify(dict(trial, errors=11), full, 5, 2))
