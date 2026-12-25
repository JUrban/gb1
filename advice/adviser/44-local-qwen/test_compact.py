"""Lossless reconstruction, placement, token budgets and a no-generation check."""
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import compact as c
from test_choice import mock


class Compact(unittest.TestCase):
    def test_round_trip(self):
        parts = [" ".join(s) for n in range(4) for s in product(("alpha","beta"), repeat=n)]
        for opts in product(parts, repeat=3):
            for m in c.NOTES:
                self.assertEqual(c.recover(c.render(list(opts), m), m), (list(opts), [x == opts[0] for x in opts]))

    def test_phrase(self):
        a = "a rather long beginning and a rather long ending"
        opts = [a.replace("and", x) for x in ["and", "or", "und", "or else"]]
        self.assertIn("and → or", c.render(opts, "replace"))
        self.assertIn("beginning <> a rather", c.render(opts, "frame"))
        for m in c.NOTES:
            for special in ["∅", "→", "<>", "a  b"]:
                words = opts+[a+" "+special]
                self.assertEqual(c.recover(c.render(words,m),m)[0], words)
        with self.assertRaises(ValueError):
            c.recover("  1 first : A B A\n  2 : A → C","replace")

    def test_system_and_order(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            mock(root)
            a = c.choice.design(root,30,"forward")
            for m in c.NOTES:
                req, counts = c.rewrite(a,m)
                self.assertEqual(req["schema"],a[2]["schema"])
                self.assertEqual(counts["options"],2)
                self.assertTrue(req["system"].startswith(a[2]["system"]))
                with self.assertRaises(ValueError):
                    c.rewrite(c.choice.design(root,30,"reverse"),m)
        with self.assertRaises(ValueError):
            c.SizeOnly(1,"none").request("/v1/chat/completions")

    def test_threshold(self):
        self.assertTrue(c.tally([100,100],[105,65],{})["qualified"])
        self.assertFalse(c.tally([100,100],[106,64],{})["qualified"])
        self.assertFalse(c.tally([100,100],[105,66],{})["qualified"])
