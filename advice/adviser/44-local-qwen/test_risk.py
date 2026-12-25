"""Brute-force checks on invented word strings only."""
from itertools import product
from math import exp
import unittest

import editdistance
from risk import CRITERIA, decide, risk, selection


class Risk(unittest.TestCase):
    def test_numeric(self):
        for words in product(["", "a", "a b", "a a", "b c a"], repeat=3):
            values = [1.25, 0, 0.6]
            i, cost = risk(words, values, "a b a")
            def direct(draft):
                return sum(exp(z)*editdistance.eval(w.split(), draft.split())
                           for w, z in zip(words, values)) / sum(map(exp, values))
            self.assertAlmostEqual(cost, direct("a b a"))
            self.assertAlmostEqual(direct(words[i]), min(map(direct, words)))

    def test_shift_tie_and_malformed(self):
        self.assertEqual(risk(["a", "b"], [9999, 9999], ""), (0, 1))
        self.assertEqual(risk(["a", "b"], [-9999, -9999], "b"), (0, .5))
        with self.assertRaises(ValueError):
            risk(["a"], [], "")
        with self.assertRaises(ValueError):
            risk(["a"], [float("nan")], "")

    def test_medoid(self):
        beam = [dict(text=t, score=s) for t, s in (("x y", 0), ("a y", -.1), ("a z", -.2))]
        d = decide(beam, [dict(logp=0)] * 3, "a b")
        self.assertEqual(d["pick"], dict(first=0, combined=0, mbr_beam=1, mbr_combined=1))
        self.assertFalse(d["inside"])

    def test_selection_before_scoring(self):
        rows = {(2, i): dict(priority=dict.fromkeys(CRITERIA, i == 19)) for i in reversed(range(20))}
        for keys in selection(rows).values():
            self.assertEqual(keys, [(2, 19)] + [(2, i) for i in range(17)])


if __name__ == "__main__":
    unittest.main()
