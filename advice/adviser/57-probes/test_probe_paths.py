"""Invented words only. No documents, models or editor files."""
from itertools import product
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"scripts"))
import score1927 as s
from probe_paths import audit


def brute(ref,hyp,cuts,gap):
    """Enumerate edit scripts directly, including every free start and finish."""
    n,m = len(ref),len(hyp)
    best = n+1
    roles = []

    def walk(i,j,left,cost,path):
        nonlocal best,roles
        if cost>best:
            return
        if i==n:
            if cost<best:
                best = cost
                roles = [set() for _ in hyp]
            for options,kind in zip(roles,path+["free"]*(m-j),strict=True):
                options.add(kind)
            return
        walk(i+1,j,left,cost+1,path)
        if j<m:
            hit = ref[i]==hyp[j]
            walk(i+1,j+1,left,cost+(not hit),path+["match" if hit else "charged"])
            walk(i,j+1,left,cost+1,path+["charged"])
        if left and i:
            for end in range(j+gap,m+1):
                walk(i,end,left-1,cost,path+["free"]*(end-j))
    for start in range(m+1):
        walk(0,start,cuts,0,["free"]*start)
    return best,roles


class TestProbes(unittest.TestCase):
    def compare_probe(self,r,h,k,g):
        value,roles = audit(r,h,k,g)
        self.assertEqual(value,s.pieces(r,h,k,g)[0])
        for j,states in enumerate(roles):
            self.assertTrue(states)
            test = list(h)
            test[j] = object()
            self.assertEqual(s.pieces(r,test,k,g)[0]-value,int(states=={"match"}))
        return value,roles

    def test_examples(self):
        r,h = map(s.words,("und so ist das hier","und so ist ist das hier"))
        fixed = {"match"}
        both = {"match","charged"}
        self.assertEqual(self.compare_probe(r,h,2,15),(1,[fixed,fixed,both,both,fixed,fixed]))
        r,h = map(s.words,("so ist das","so ist ist das"))
        edge = {"match","free"}
        self.assertEqual(self.compare_probe(r,h,2,15),(1,[edge,both|edge,both|edge,edge]))
        self.assertEqual(audit(["a"],["a","a"]),(0,[{"match","free"}]*2))
        middle = ["z"]*15
        self.assertEqual(audit(["a","b"],["a"]+middle+["b"]),
                         (0,[fixed]+[{"free"}]*15+[fixed]))
        self.assertEqual(audit(["a","b","c"],["a","z","c"]),(1,[fixed,{"charged"},fixed]))

    def test_exhaustive(self):
        cases = lambda limit:[t for n in range(limit+1) for t in product("ab",repeat=n)]
        for r,h,(k,g) in product(cases(3),cases(4),[(0,15),(1,1),(2,2)]):
            self.assertEqual(self.compare_probe(r,h,k,g),brute(r,h,k,g),(r,h,k,g))

    def test_two_long_gaps(self):
        rng = random.Random(570)
        for _ in range(50):
            self.compare_probe(rng.choices("abc",k=8),rng.choices("abc",k=40),2,15)
        self.assertEqual(audit("abc","a"+"x"*15+"b"+"y"*15+"c")[0],0)

    def test_invalid(self):
        for k,g in ((1,0),(-1,15),(0.5,2)):
            with self.assertRaises(ValueError):
                audit([],[],k,g)
