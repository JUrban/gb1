"""All ordered label pairs and synthetic tables. No experiment inputs."""
from itertools import product
from unittest import TestCase

from h19_decisions import LABELS, OTHER, FAILURES, ARMS, agree, changes, group


class Decisions(TestCase):
    def test_orders(self):
        for a, b in product(LABELS+OTHER+FAILURES, repeat=2):
            expected = {("A", "B"): "A", ("B", "A"): "B", ("other", "other"): "other"}
            self.assertEqual(agree(a, b), expected.get((a, b), "unresolved"))
        with self.assertRaises(ValueError):
            agree("A", "c")

    def test_abstention(self):
        pairs = [("primary", "primary")]*10+[("secondary", "secondary")]*2+[("secondary", "unresolved")]*4
        r = changes(pairs, True)
        self.assertEqual((r["n"], r["common"], r["common_net"], r["overall_net"]), (16, 12, 0, 0))
        self.assertFalse(r["advance"])
        self.assertNotIn("advance", changes(pairs, False))

    def test_limits(self):
        for n in range(1, 21):
            for old in range(n+1):
                for new in range(n+1):
                    pairs = [("primary" if i < old else "secondary", "primary" if i < new else "secondary")
                             for i in range(n)]
                    r = changes(pairs, True)
                    self.assertEqual(r["advance"], new-old >= 3 and new/n >= 0.75)
                    self.assertEqual((r["n"], r["common"], r["common_net"], r["overall_net"]),
                                     (n, n, new-old, new-old))
        # All correct with ink, but only one direct correction.
        self.assertFalse(changes([("secondary", "primary")]+[("unresolved", "primary")]*4, True)["advance"])

    def test_oriented_counts(self):
        answers = {"a": {k: dict(forward="A", reverse="A") for k in ARMS},
                   "b": dict(gallery=dict(forward="other", reverse="length"),
                             target=dict(forward="B", reverse="A"))}
        result = group({"a": "A", "b": "B"}, answers, controls=False)
        self.assertEqual(result["forward"]["matrix"][0][0], 1)
        self.assertEqual(result["both"]["matrix"][3], [1, 0, 0, 1])
        self.assertEqual(result["failures"], {"gallery/length": 1})
        self.assertEqual(result["opposite_word"], {"target": 1, "gallery": 1})
        with self.assertRaises(ValueError):
            group({"a": "A"}, answers, controls=False)
        del answers["b"]["target"]["forward"]
        with self.assertRaises(ValueError):
            group({"a": "A", "b": "A"}, answers, controls=False)
