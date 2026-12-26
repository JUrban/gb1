from functools import lru_cache
from itertools import product
import unittest

import shared_spans as s


@lru_cache(None)
def must(a,b):
    """Enumerate all paths through a tiny edit grid, retaining exact-match edges."""
    paths = []
    def walk(i,j,cost,seen):
        if i==len(a) and j==len(b):
            paths.append((cost,seen))
        if i<len(a):
            walk(i+1,j,cost+1,seen)
        if j<len(b):
            walk(i,j+1,cost+1,seen)
        if i<len(a) and j<len(b):
            walk(i+1,j+1,cost+(a[i]!=b[j]),seen|({(i,j)} if a[i]==b[j] else set()))
    walk(0,0,0,set())
    best = min(c for c,_ in paths)
    return dict(set.intersection(*(m for c,m in paths if c==best)))


class Spans(unittest.TestCase):
    def test_all_short_binary_triples(self):
        strings = [a for n in range(4) for a in product("ab",repeat=n)]
        for a,b,c in product(strings,repeat=3):
            x,y = must(a,b),must(a,c)
            expected = [(i,x[i],y[i]) for i in sorted(x.keys()&y.keys())]
            self.assertEqual(s.anchors(a,b,c),expected)
            first,full,brief = (" ".join(k) for k in (a,b,c))
            value = s.combine(first,full,brief)[0]
            self.assertEqual(value,s.combine(first,brief,full)[0])
            if b==c:
                self.assertEqual(value,full)
            if a in (b,c):
                self.assertEqual(value,first)

    def test_shared_insertion_deletion_and_substitution(self):
        for a,b,c,want in (("x z","ab x a","ab x b","ab x z"),
                           ("u x z","x a","x b","x z"),
                           ("a b x z","m n x c","m n x d","m n x z")):
            self.assertEqual(s.combine(a,b,c)[0],want)
            self.assertEqual(s.combine(a,b,c,whole=True)[0],a)

    def test_protect_formula_but_allow_other_change(self):
        out,detail = s.combine("¤, x z","a x b","a x b")
        self.assertEqual(out,"¤, x b")
        self.assertEqual((detail["accepted"],detail["protected"]),(1,1))
        self.assertEqual(s.combine("a ¤ c","b ¤ d","b ¤ e")[0],"b ¤ c")

    def test_repeated_token_is_no_anchor(self):
        self.assertEqual(s.anchors("a a".split(),["a"],["a"]),[])
        self.assertEqual(s.combine("a a","a","a")[0],"a")

    def test_same_call_includes_retry_history(self):
        def page(arm,history):
            return dict(arm=arm,page=3,calls=[dict(targets=[2,4],attempts=[dict(sha256=x) for x in history])])
        a,b = page("full",["x"]),page("first",["x","y"])
        self.assertEqual(s.request_overlap([a,b]),{(3,2):False,(3,4):False})
        with self.assertRaises(ValueError):
            s.request_overlap([a,a,b])
        with self.assertRaises(ValueError):
            s.request_overlap([a])
