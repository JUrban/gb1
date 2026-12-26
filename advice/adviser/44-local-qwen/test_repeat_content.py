from collections import Counter
from itertools import product
import unittest

from paired_regions import Region
from paired_content import Diplomatic
from repeat_content import compare,components,match_pattern


def record(text,role="body"):
    return Diplomatic(text,role,"low")


def regions(*rows):
    return [Region(i,tuple(a),(1,1,3,4)) for i,a in enumerate(rows,1)]


class Repeats(unittest.TestCase):
    def test_small_graphs(self):
        # Each of two source rows has a nonempty subset of two region records.
        # They are joined iff one record on either side covers both.
        cases = []
        for x,y in product((1,2,3),repeat=2):
            geom = regions(*[[i for i,v in enumerate((x,y)) if v&bit] for bit in (1,2)])
            cases.append((geom,bool(x&y)))
        for (a,merged),(b,joined) in product(cases,repeat=2):
            parts = list(components([0,1],a,b))
            self.assertEqual([r for r,_,_ in parts if r],[(0,1)] if merged or joined else [(0,),(1,)])
            self.assertEqual(sum(not r for r,_,_ in parts),sum(not g.rows for g in a+b))
            for col in (1,2):
                self.assertCountEqual([n for part in parts for n in part[col]],[1,2])

    def test_transitive_split(self):
        a,b = regions([0,1],[2]),regions([0],[1,2],[])
        result = compare([0,1,2],a,{1:record("a b"),2:record("c")},b,
                         {1:record("a"),2:record("b c"),3:record("extra")},{0:"a",1:"b",2:"c"})
        self.assertEqual(result["all"]["words_all_same"],1)
        self.assertEqual(result["all"]["initial_strict_denominator"],3)
        self.assertEqual(result["repeat_supplemental"]["nonblank"],1)
        self.assertEqual(result["single"]["components"],0)

    def test_role_flags_in_either_reader(self):
        geom = regions([0],[1])
        a = {1:record("a","addition"),2:record("b")}
        b = {1:record("a"),2:record("$x$","cancellation")}
        c = compare([0,1],geom,a,geom,b,{0:"a",1:"b"})["all"]
        self.assertEqual((c["exclude_addition"], c["exclude_cancellation"], c["excluded"]), (1,1,2))
        self.assertEqual((c["math_comparable"], c["repeat_marks"]), (2,1))

    def test_pair_exclusions_and_mark_counts(self):
        geom = regions([0],[1],[2],[3])
        a = {1:record("a $x$"),2:record("a"),3:record("d"),4:record("z","rule")}
        b = {1:record("A $x$"),2:record("b"),3:record("[d?]"),4:record("z")}
        res = compare([0,1,2,3],geom,a,geom,b,{0:"c",1:"b",2:"d",3:"z"})
        self.assertEqual(res["all"],res["single"])
        c = res["all"]
        for key in ("literal_repeat_strict","words_initial_repeat","words_repeat_strict",
                    "exclude_nontext","exclude_doubt","initial_strict_count_shortfall"):
            self.assertEqual(c[key],1,key)
        self.assertEqual(c["math_comparable"],3)
        self.assertEqual(c["eligible"],2)
        self.assertEqual(c["initial_strict_edits"],2)
        self.assertEqual(c["repeat_strict_edits"],1)

    def test_patterns_distinguish_blank(self):
        patterns = Counter(match_pattern(*t) for t in product(("","x","y"), repeat=3))
        self.assertEqual(patterns,dict(all_empty=1,all_same=2,initial_repeat=4,
                                       initial_strict=4,repeat_strict=4,no_nonempty_pair=12))

    def test_do_not_use_the_union_to_hide_omissions(self):
        with self.assertRaisesRegex(ValueError,"unaccounted"):
            list(components([1,2],regions([1]),regions([2])))
        with self.assertRaisesRegex(ValueError,"roster"):
            compare([1],regions([1]),{1:record("a")},regions([1]),{1:record("a")},{2:"b"})
