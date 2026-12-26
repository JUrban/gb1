"""Compare the prefix/suffix split to every edit script on a small alphabet."""
from itertools import product
import unittest

from paths59 import MARK, compare, targets


def brute(a,b,g):
    best = len(a)+len(b)+1
    positions = set()
    def visit(i,j,at,cost):
        nonlocal best
        if cost>best:
            return
        if i==len(a) and j==len(b):
            if cost<best:
                positions.clear()
                best = cost
            positions.add(at)
            return
        if i<len(a) and j<len(b):
            visit(i+1,j+1,j if i==g else at,cost+(a[i]!=b[j]))
        if i<len(a):
            visit(i+1,j,at,cost+1)
        if j<len(b):
            visit(i,j+1,at,cost+1)
    visit(0,0,None,0)
    return positions


class Paths(unittest.TestCase):
    def test_exhaustive(self):
        rows = [r for n in range(5) for r in product("ab",repeat=n)]
        cases = 0
        for seq,dec in product(rows,repeat=2):
            for i in range(len(seq)):
                self.assertEqual(targets(seq,dec,i),brute(seq,dec,i))
                cases += 1
        self.assertEqual(cases,3038)

    def test_both_choose_same_index_despite_tie(self):
        self.assertEqual(compare(MARK,("ab","cd"),"ab ab"),("same_spelling","A"))
        self.assertEqual(compare(MARK,("ab","cd"),"ef ab"),("other_word","A"))
        self.assertEqual(compare(MARK,("ab","cd"),"ab"),("forced","A"))

    def test_deletion(self):
        self.assertEqual(targets(["a","a"],["a"],0),{0,None})
        self.assertEqual(compare(MARK,("ab","cd"),""),("unresolved",None))
