import unittest
from unittest.mock import patch

from notebook_panels import geometry, panels, pool
from transfer import order


class Panels(unittest.TestCase):
    def test_membership(self):
        plan = panels(order())
        self.assertEqual({name: len(keys) for name, keys in plan.items()},
                         {"1927": 110, "1927_audit": 3, "1934": 63, "1934_audit": 3,
                          "1934_without_b024": 62, "1934_without_repeats": 58, "1934_alice_61": 61,
                          "1934_outside_all_repeats": 54, "1934_first_views": 58,
                          "1934_first_views_no_blank": 57})
        self.assertEqual(set(plan["1934"])-set(plan["1934_without_repeats"]),
                         {"B022", "B023", "B024", "B026", "B027"})
        self.assertEqual(set(plan["1934"])-set(plan["1934_without_b024"]), {"B024"})
        self.assertEqual(set(plan["1934"])-set(plan["1934_alice_61"]), {"B024", "B042"})
        self.assertIn("B042", plan["1934_without_repeats"])
        self.assertIn("B025", plan["1934_without_repeats"])
        self.assertTrue(set(plan["1934_audit"]) <= set(plan["1934_without_repeats"]))
        with self.assertRaises(ValueError):
            panels([k for k in order() if k != "B024"])
        with self.assertRaises(ValueError):
            panels(order()+["A018"])

    def test_new_repeats_do_not_redefine_existing_subsets(self):
        plan = panels(order())
        old = set(plan["1934_without_repeats"])
        first = set(plan["1934_first_views"])
        outside = set(plan["1934_outside_all_repeats"])
        self.assertEqual(old - outside, {"B046", "B047", "B050", "B051"})
        self.assertEqual(first - outside, {"B022", "B023", "B046", "B047"})
        self.assertEqual(first - set(plan["1934_first_views_no_blank"]), {"B042"})
        self.assertEqual(first - set(plan["1934_alice_61"]), {"B042"})
        self.assertIn("B025", outside)
        self.assertTrue(set(plan["1934_audit"]) <= outside)

    def test_aggregate(self):
        values = {k: dict(all={"count": 100 if k == "B024" else 1},
                          single={}, supplemental={}, layout={}) for k in order()}
        values["B026"]["single"]["tied"] = 2
        report = pool(values)
        self.assertEqual(report["1934"]["all"]["count"], 162)
        self.assertEqual(report["1934_without_b024"]["all"]["count"], 62)
        self.assertEqual(report["1934_without_b024"]["single"]["tied"], 2)
        self.assertEqual(report["1934_without_repeats"]["all"]["count"], 58)
        self.assertEqual(report["1934_without_repeats"]["single"]["tied"], 0)
        self.assertEqual(report["1927"]["all"]["count"], 110)
        for v in (False, 1.1, -2, "text"):
            values["A001"]["all"]["count"] = v
            with self.assertRaises(ValueError):
                pool(values)

    def test_geometry(self):
        data = [[i, "d"] for i in range(1, 64)]
        with patch("notebook_panels.roster", return_value=data):
            r = geometry(None)
            self.assertEqual(r["all"]["proposed"] - r["without_b024"]["proposed"], 24)
            self.assertEqual(r["all"]["proposed"] - r["without_repeats"]["proposed"],
                             r["repeated_positions"]["proposed"])
            data.pop()
            with self.assertRaises(ValueError):
                geometry(None)
