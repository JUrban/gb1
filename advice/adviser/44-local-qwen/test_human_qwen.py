from itertools import product
from unittest import TestCase
from unittest.mock import patch

import human_qwen as h


class ThirdVote(TestCase):
    def test_constant_direction(self):
        for primary, direction in product("AB", repeat=2):
            keys = {i: ("opus_chain" if i < 16 else "sol_chain", primary) for i in range(19)}
            votes = {i: {a: dict(forward=direction, reverse="A" if direction=="B" else "B")
                         for a in h.ARMS} for i in keys}
            result = h.discordant(keys, votes, "both")
            self.assertEqual(result["target"]["opus"], 16 if primary == direction else 3)
            self.assertEqual(result["target"]["against_opus"]["excess"], 0)
            self.assertFalse(result["reaches_three"])

    def test_switches(self):
        p = dict(forward="A", reverse="B")
        s = dict(forward="B", reverse="A")
        keys = {i: ("opus_chain" if i < 4 else "sol_chain", "A") for i in range(8)}
        decisions = {i:dict(gallery=s,target=p) if i < 5 else dict(gallery=p,target=s) for i in keys}
        decisions[6]["target"] = dict(forward="other",reverse="other")
        decisions[7]["target"] = dict(forward="B",reverse="B")
        result = h.discordant(keys, decisions, "both")
        self.assertEqual(result["switches"], {"opus":5,"sol":1})
        self.assertEqual((result["target"]["other"], result["target"]["unresolved"]), (1,1))
        self.assertEqual(result["net_to_opus"], 4)
        self.assertTrue(result["reaches_three"])
        self.assertEqual(h.discordant(keys, decisions, "forward")["net_to_opus"], 5)

    def test_no_assignment_before_both_replays(self):
        with patch.object(h, "strata") as lookup, patch.object(h, "sealed", side_effect=[({},{}),ValueError]):
            with self.assertRaises(ValueError):
                h.evaluate(None,None,None,None)
            lookup.assert_not_called()
