import unittest
from collections import Counter, defaultdict

import audit as a
from paired_regions import Region
from paired_content import Diplomatic


def line(text, **changes):
    return {**dict.fromkeys(a.STAGES,text), **changes}


class Audit(unittest.TestCase):
    def test_only_direct(self):
        rows = {1:{"layout":{"struck":"all","roles":[]}},2:{"layout":None}}
        refs = [Region(1,(1,2)),Region(2,(2,))]
        doc = {1:Diplomatic("word","body","high"),2:Diplomatic("other","cancellation","high")}
        out = a.direct_layout(rows,refs,doc)
        self.assertEqual((out["all_cancelled"],out["none_cancelled"],out["multirow"]),(0,1,2))
        with self.assertRaises(ValueError):
            a.direct_layout(rows,[refs[1]],doc)

    def test_fixed_position_and_distinct_contributions(self):
        out = defaultdict(Counter)
        a.compare_component(out,[Diplomatic("a b c d","body","high")],
                            [line("a",qwen="b c",final="c d")])
        self.assertEqual(out["mandatory_mask"], {"100":1,"010":1,"011":1,"001":1})
        self.assertEqual(out["qwen_to_final"], {"kept":1,"gained":1,"lost":1,"more":0,"less":0})
        self.assertEqual(out["population"]["eligible"],1)
        self.assertEqual(out["qwen"]["edits"],2)

    def test_duplicate_unforced(self):
        out = defaultdict(Counter)
        a.compare_component(out,[Diplomatic("a a","body","high")],
                            [line("a",final="a a")])
        self.assertEqual(out["first"]["matched"],1)
        self.assertEqual(out["first"]["mandatory"],0)
        self.assertEqual(out["mandatory_mask"],{"001":2})

    def test_all_or_no_distance(self):
        for layer in a.STAGES:
            out = defaultdict(Counter)
            a.compare_component(out,[Diplomatic("a b","body","high")],
                                [line("a b",**{layer:"a [] b"})])
            self.assertEqual(out["population"]["eligible"],0)
            for k in a.STAGES:
                self.assertNotIn("denominator",out[k])
                self.assertEqual(out[k]["matched"],2)


if __name__=="__main__":
    unittest.main()
