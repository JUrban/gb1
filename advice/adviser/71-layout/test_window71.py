from itertools import combinations
import unittest
import numpy as np
from read71 import judge, stable
from window71 import alternative, blocks, select, view
from score_window71 import measure


class Window(unittest.TestCase):
    def test_best_nonphysical(self):
        rng = np.random.default_rng(42)
        for n in range(1,5):
            for m in range(1,5):
                p = rng.random((n,m))
                scores = []
                for ix in combinations(range(n+m),n):
                    cost = sum(2*p[j,:i-j].sum()-(i-j) for j,i in enumerate(ix))
                    if ix!=tuple(range(n)):
                        scores.append(cost)
                order,forced,margin = alternative(p)
                self.assertAlmostEqual(margin,max(scores))
                self.assertEqual(forced,max(scores)<0)
                for s in (0,1):
                    self.assertEqual([k for a,k in order if a==s],list(range((n,m)[s])))

    def test_flips(self):
        c = dict(flip=1,left="a",right="b",shuffled="c",
                 orders=[[["w1","ein"],["w2","Satz"]],[["w2","Satz"],["w1","ein"]]])
        x = view(c,"middle",0)
        self.assertNotIn("following",x)
        self.assertEqual(view(c,"shuffled",0)["following"],"c")
        a = dict(choice="Y",connection="yes",rival="no",left="w1",right="w2")
        self.assertEqual(judge(x,1,a),"keep")
        self.assertEqual(judge(x,1,dict(a,choice="X")),"invalid_link")
        y = view(c,"full",1)
        self.assertEqual(judge(y,0,dict(a,choice="X")),"keep")
        self.assertEqual(stable("move","keep"),"unstable")
        self.assertEqual(stable("invalid_link","move"),"invalid")

    def test_token_attachment(self):
        self.assertEqual(blocks(["¤","hat","¤","Sinn","¤"]),[["¤","hat"],["¤","Sinn","¤"]])

    def test_disjoint_targets(self):
        cards = [dict(page=p,line=i,margin=s,right=str(p)) for p,i,s in
                 [(1,1,0),(1,2,2),(1,3,1),(2,5,-1)]]
        a = select(cards)
        self.assertEqual([c["line"] for c in a],[2,5])
        self.assertEqual([c["shuffled"] for c in a],["2","1"])

    def test_run_costs(self):
        card = {"path":[[1,0],[0,0]]}
        r = measure(["b","a","c"],[["a"],["b"],["c"]],{0:(0,card)},
                    {"x":["move"],"y":["invalid"]})
        self.assertEqual(r,dict(physical=2,every=0,best=0,x=0,y=2))
