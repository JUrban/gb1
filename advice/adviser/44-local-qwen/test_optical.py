"""Brute-force checks on invented CTC distributions, no files or GPU needed."""
import itertools
import math
import unittest

import torch

from optical import decide, insertion, inserts, scores
from htr.charset import STOI


class OpticalTest(unittest.TestCase):
    def test_ctc_sums_paths_including_repeats_and_empty(self):
        symbols = ["", "a", "b"]
        for n in range(1, 7):
            probs = torch.rand(n, 3, generator=torch.Generator().manual_seed(n), dtype=torch.double)
            probs /= probs.sum(1, keepdim=True)
            lp = torch.full((n, 1+max(STOI.values())), -math.inf, dtype=torch.double)
            lp[:, [0, STOI["a"], STOI["b"]]] = probs.log()
            total = {}
            for path in itertools.product(range(3), repeat=n):
                letters = "".join(symbols[k] for k, _ in itertools.groupby(path))
                total[letters] = total.get(letters, 0) + math.prod(float(probs[t, j]) for t, j in enumerate(path))
            candidates = list(total) + ["a" * (n + 1), "z"]
            result = scores(lp, candidates, batch=3)
            for s, weight in zip(candidates, result, strict=True):
                self.assertAlmostEqual(math.exp(weight), total.get(s, 0), places=11)

    def test_duplicate_insertions_are_one_decision_with_the_earliest_slot(self):
        variants = inserts("a b", ["a", "b"])
        self.assertEqual(list(variants), ["a a b", "b a b", "a b b", "a b a"])
        self.assertEqual(variants["a b b"], (1, "b"))
        self.assertEqual(insertion(variants, [-10, -5, -5, -8, -9])["after"], 0)
        self.assertIsNone(insertion(variants, [-10, -8, -9, -9, -9]))
        self.assertIsNone(insertion(variants, [-math.inf, -8, -9, -9, -9]))

    def test_ties_prefer_near(self):
        self.assertEqual(decide([-math.inf, -math.inf]), "near")
        self.assertEqual(decide([-5, -5]), "near")
        self.assertEqual(decide([-5, -4]), "far")

    def test_scoring_accepts_boundaries_and_requires_validated_gain(self):
        from optical_insert_score import apply
        seq = ["wort"]
        for pos in (0, 1):
            proposal = dict(after=pos, word="die", gain=round(math.log(10), 8))
            self.assertEqual(apply(seq, proposal)[pos], "die")
        for proposal in (dict(after=2, word="die", gain=3), dict(after=0, word="die", gain=2),
                         dict(after=0, word="die", gain=math.inf), dict(after=False, word="die", gain=3)):
            with self.assertRaises(ValueError):
                apply(seq, proposal)
        self.assertEqual(seq, ["wort"])


if __name__ == "__main__":
    unittest.main()
