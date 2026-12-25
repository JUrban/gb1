"""Enumerate the conditional reference distribution independently on synthetic groups."""
from collections import Counter
from itertools import product
from unittest import TestCase

from h15c_eval import histogram, permutation, attach, rule


class Exact(TestCase):
    def test_complete(self):
        for size in range(1, 7):
            keys = list(product("AB", repeat=size))
            for choices in product(("A", "B", "other", "unresolved"), repeat=size):
                brute = [Counter() for _ in range(size+1)]
                for k in keys:
                    hits = sum(t == p for t, p in zip(k, choices))
                    brute[k.count("A")][hits] += 1
                for a, truth in enumerate(brute):
                    self.assertEqual(histogram(choices, a), truth)

    def test_blocks(self):
        def row(n, t, p):
            return dict(stratum=n, truth=t, choices=dict(guide=p))
        rows = [row(i, t, t) for i in [0, 1, 2] for t in "AB"] + [row(3, "A", "A")]
        trial = permutation(rows, "guide")
        self.assertEqual(trial["distribution"], {1: 1, 3: 3, 5: 3, 7: 1})
        self.assertEqual(trial["mixed_rows"], 6)
        self.assertEqual(trial["tail_count"], 1)
        self.assertEqual(trial["p"], 1/8)
        self.assertEqual(trial["expected"], 4)
        rows[0]["choices"]["guide"] = "B"
        self.assertEqual(permutation(rows, "guide")["tail_count"], 2)

    def test_no_variation(self):
        for choices in ("AA", "BB"):
            rows = [dict(stratum=1, truth=t, choices={"bare": p}) for t, p in zip("AB", choices)]
            trial = permutation(rows, "bare")
            self.assertEqual(trial["mixed_rows"], 2)
            self.assertIsNone(trial["p"])
        self.assertEqual(histogram(["other", "unresolved"], 1), Counter({0: 2}))

    def test_split(self):
        qs = [dict(candidates=["U", "V"], examples=[[1], [1]], rows=[dict(images=[5], places=1)]*3)]
        key = [dict(q=1, row=f"x{i:02}", page=p, line=j, truth="A", letter="U", other="V", refs_both=True)
               for i, (p, j) in enumerate([(120, 3), (3, 4), (11, 8)], 1)]
        for plan, expected in (("original", [True, False, True]), ("single", [False]*3)):
            self.assertEqual([r["omit"] for r in attach(plan, qs, key[::-1])], expected)
        key[2]["line"] = 9
        with self.assertRaises(ValueError):
            attach("original", qs, key)

    def test_threshold(self):
        a = dict(correct=29, letters=33, wrong=4, conditional=dict(p=.05, tail_count=1, assignments=20))
        clean = dict(guide=a, bare=dict(wrong=4), gains=dict(net=2))
        single = dict(guide=dict(wrong=2), bare=dict(wrong=2))
        self.assertTrue(rule(clean, single)["advance"])
        self.assertTrue(rule(clean, single)["retain_examples"])
        a["correct"] = 28
        self.assertFalse(rule(clean, single)["advance"])
        a["correct"] = 29
        a["conditional"]["assignments"] = 19
        self.assertFalse(rule(clean, single)["advance"])
        single["guide"]["wrong"] += 1
        self.assertFalse(rule(clean, single)["retain_examples"])
