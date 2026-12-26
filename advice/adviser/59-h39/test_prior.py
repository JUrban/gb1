from itertools import product
import unittest

from prior import TARGET, OTHER, decide, locate_word, position


def enumerate_paths(text,seq,i=0,j=0):
    if i==len(text) and j==len(seq):
        yield 0,set(),set()
    if j<len(seq):
        for d,p,f in enumerate_paths(text,seq,i,j+1):
            yield d+1,p,f
    if i<len(text):
        for d,p,f in enumerate_paths(text,seq,i+1,j):
            yield d+1,p|({-1} if text[i]==TARGET else set()),f
        if j<len(seq):
            fixed = text[i] not in (TARGET,OTHER)
            for d,p,f in enumerate_paths(text,seq,i+1,j+1):
                yield (d+int(fixed and text[i]!=seq[j]),p|({j} if text[i]==TARGET else set()),
                       f|({(i,j)} if fixed and text[i]==seq[j] else set()))


class Prior(unittest.TestCase):
    def test_exact(self):
        n = 0
        for size in range(1,4):
            for text in product(("a","b",TARGET,OTHER),repeat=size):
                if text.count(TARGET)!=1:
                    continue
                for m in range(4):
                    for seq in product(("a","b"),repeat=m):
                        options = list(enumerate_paths(text,seq))
                        best = min(d for d,_,_ in options)
                        loc = set.union(*(p for d,p,f in options if d==best))
                        anchors = set.intersection(*(f for d,p,f in options if d==best))
                        self.assertEqual(locate_word(text,seq),(best,loc,anchors))
                        n += 1
        self.assertEqual(n,510)

    def test_anchors_and_gaps(self):
        self.assertEqual(position("der [HERE] genug",["der","satz","genug"]),(1,True))
        self.assertEqual(position("[HERE] genug",["satz","genug"]),(0,True))
        self.assertEqual(position("der [HERE] genug",["der","satz","ist"]),(1,False))
        # Either delete the wildcard or consume "genug" and delete the literal neighbour.
        self.assertEqual(position("der [HERE] genug",["der","genug"]),("ambiguous",False))
        self.assertEqual(position("der [HERE]",["der","satz","satz"]),("ambiguous",False))
        self.assertEqual(position("[HERE]",["satz"]),("no_anchor",False))

    def test_alternatives_only_after_anchoring(self):
        seq = ["der","satz"]
        j,b = position("der [HERE]",seq)
        self.assertTrue(b)
        self.assertEqual(decide(j,("Satz","Sätze"),seq),"A")
        self.assertEqual(decide(j,("Sätze","Satz"),seq),"B")
        self.assertEqual(decide(j,("Satz","satz."),seq),"same")
        self.assertEqual(decide(j,("ein Satz","Satz"),seq),"compound")
        self.assertEqual(decide(j,("Anfang","Ende"),seq),"other")


if __name__=="__main__":
    unittest.main()
