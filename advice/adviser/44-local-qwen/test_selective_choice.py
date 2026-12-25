"""Synthetic tie order, control, full coverage and abstention checks."""
from unittest import TestCase
from selective_choice import grouped


class Groups(TestCase):
    def setUp(self):
        self.plan = dict(groups=[dict(page=p, index=i, targets=[t], disagreement="1/2", length=n)
                         for p,i,t,n in [(2,0,9,13),(1,1,7,9),(1,0,3,7)]],
                         ranks=dict(disagreement=[2,1,0], length=[0,1,2]))
        self.ch = {(1,3): dict(first="x", forward="x", reverse="y"),
                   (1,7): dict(first="x", forward="y", reverse="y"),
                   (2,9): dict(first="x", forward="y", reverse="x")}

    def test_orders(self):
        p = grouped(self.plan, self.ch)
        self.assertEqual(p["keep"], 2)
        self.assertEqual(p["ranks"]["order_changes"], [2,0,1])
        self.assertEqual(p["ranks"]["switches"], [1,0,2])

    def test_unmatched(self):
        for targets in ([], [3,3], [3,7], [4]):
            self.plan["groups"][2]["targets"] = targets
            with self.assertRaises(ValueError):
                grouped(self.plan, self.ch)
        self.plan["groups"].pop()
        with self.assertRaises(ValueError):
            grouped(self.plan, self.ch)
