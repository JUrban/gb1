from collections import Counter
from itertools import product,combinations
import unittest

from crossover_eval import compare
from crossover_overlap import partition, recount
from test_crossover_eval import example


class Durations(unittest.TestCase):
    def test_integer_ticks(self):
        for intervals in product(list(combinations(range(6),2)),repeat=3):
            ticks = Counter(sum(a<=t<b for a,b in intervals) for t in range(5))
            self.assertEqual(partition(5,intervals),ticks)
        for span in ((1,1),(3,2),(-1,2),(4,6),(True,2)):
            with self.assertRaises(ValueError):
                partition(5,[span])

    def test_recount_and_duration(self):
        plan,rs = example()
        c = recount(rs,compare(plan,rs))
        self.assertEqual(c["D"]["outstanding_ns"], [0,0,1280])
        self.assertEqual(c["S"]["outstanding_ns"], [0,2560,0])
        self.assertEqual(c["S"]["double_percent"],0)
        self.assertEqual(c["D"]["double_percent"],100)
        rs[1]["intervals"][0][0][0] += 2
        rs[1]["ns"] += 4
        stats = compare(plan,rs)
        self.assertEqual(recount(rs,stats)["D"]["outstanding_ns"],[4,2,1278])
        stats["qualified"] = False
        with self.assertRaises(ValueError):
            recount(rs,stats)

    def test_invalid_or_withheld(self):
        plan,rs = example()
        ref = compare(plan,rs)
        with self.assertRaises(ValueError):
            recount(rs,dict(ref,withheld="incomplete"))
        rs[1]["rows"][1]["answer"] = "draft"
        with self.assertRaises(ValueError):
            recount(rs,ref)
