import itertools
import unittest

import word_score as m


class Bounds(unittest.TestCase):
    def test_phrase_bound(self):
        # Reference implementation materialises all optional edits in the original coordinates.
        checked = 0
        for n in range(3):
            for original in itertools.product("ab",repeat=n):
                sites = [(k,True) for k in range(n+1)]+[(k,False) for k in range(1,n+1)]
                for mask in range(1<<len(sites)):
                    opts = [dict(k=k,ins=ins,cands=(["a b","a"] if ins else ["b","-"]))
                            for j,(k,ins) in enumerate(sites) if mask & (1<<j)]
                    candidates = []
                    for route in itertools.product(range(3),repeat=len(opts)):
                        choices = [dict(k=v["k"],ins=v["ins"],new=v["cands"][idx-1],verdict="change",cert=90)
                                   for v,idx in zip(opts,route) if idx]
                        candidates.append(m.sw.apply_decisions(original,choices))
                    for size in range(4):
                        for ref in itertools.product("ab",repeat=size):
                            brute = min(m.editdistance.eval(list(ref),x) for x in candidates)
                            self.assertEqual(m.best(ref,original,opts),brute)
                            checked += 1
        self.assertEqual(checked,2190)

    def test_new_candidate_and_interaction(self):
        first = ["x","z"]
        proposals = [dict(row=1,k=1,ins=False,cands=["a b","a"])]
        decisions = [dict(row=1,k=i,ins=False,verdict="change",cert=90,new=s)
                     for i,s in [(1,"a b"),(2,"-")]]
        counts = m.row_score(["a","b"],first,first,proposals,decisions)
        self.assertEqual(counts["before"],2)
        self.assertEqual(counts["all_floor"],1)
        self.assertEqual(counts["accepted_floor"],0)
        self.assertEqual(counts["after"],0)
        self.assertEqual(counts["unpredicted_site"],1)
        self.assertNotEqual(counts["isolated_delta"],-2)
