from collections import Counter
import itertools
import unittest

import checks as m


def brute(a,b,selected,i=0,j=0):
    if i==len(a) or j==len(b):
        yield (len(a)-i+len(b)-j,0)
        return
    for d,h in brute(a,b,selected,i+1,j+1):
        yield (d+(a[i]!=b[j]),h+(i in selected and a[i]==b[j]))
    for x,y in ((i+1,j),(i,j+1)):
        for d,h in brute(a,b,selected,x,y):
            yield (d+1,h)


class Checks(unittest.TestCase):
    def test_all_alignments(self):
        seq = ["".join(w) for n in range(4) for w in itertools.product("ab",repeat=n)]
        for a,b in itertools.product(seq,repeat=2):
            for i in range(len(a)):
                for j in range(i+1,len(a)+1):
                    selected = range(i,j)
                    paths = sorted(brute(a,b,selected))
                    counts = [h for d,h in paths if d==paths[0][0]]
                    self.assertEqual(m.hits(a,b,selected),(min(counts),max(counts)))

    def test_spans(self):
        self.assertEqual(m.classify("a a b","a b","a b"),"ambiguous")
        self.assertEqual(m.classify("a a b","a b","a"),"repeated")
        self.assertEqual(m.classify("a b","a c b","a b"),"supported")
        self.assertEqual(m.classify("a b","a c b","c"),"not_found")
        self.assertEqual(m.classify("a b","c d","b"),"contradicted")
        self.assertEqual(m.classify("a b","c d","¤"),"nonlexical")

    def test_priority(self):
        r = dict(checks=[dict(verdict="confirmed",sure=90,word="a")])
        self.assertEqual(m.category(r),"confirmed")
        r["checks"].append(dict(verdict="unsure",sure=20,word="b"))
        self.assertEqual(m.category(r),"unsure")
        r["checks"].append(dict(verdict="corrected"))
        self.assertEqual(m.category(r),"proposal")
        groups = {k:Counter() for k in ("confirmed","confirmed90","unsure")}
        row = Counter()
        m.tally(row,groups,"a c","a b","a c",r)
        self.assertEqual(groups["confirmed90"]["supported"],1)
        self.assertEqual(groups["unsure"]["contradicted"],1)
        self.assertEqual(row["saved"],1)
