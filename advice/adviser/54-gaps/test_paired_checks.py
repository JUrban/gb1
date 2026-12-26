from itertools import product
import unittest

from extra_agreement import collate,fnorm
from paired_checks import bounds,emissions


class ControlTests(unittest.TestCase):
    def tally(self,refs,hyps):
        def entry(x):
            return ("m",tuple(fnorm(x)),x)
        a = [entry(x) for x in refs]
        b = [entry(x)+(True,dict(text=x,same=True),None) for x in hyps]
        return emissions(a,b,collate.align_mixed(a,b),fnorm)

    def test_denominator(self):
        for x,y in product(range(4),repeat=2):
            c = self.tally(["A=B+C"]*x,["A=B+C"]*y)
            self.assertEqual(c["long","all"],y)
            self.assertEqual(c["long","exact"],min(x,y))
            self.assertEqual(c["long","extra"],max(0,y-x))

    def test_size_switch(self):
        c = self.tally(["A=B"],["A=B+C"])
        self.assertEqual(c["long","different_short_key"],1)
        self.assertEqual(c["long","all"],1)

    def test_ownership(self):
        bad = [("m",("A",),"A",True,dict(text="B",same=True),None)]
        with self.assertRaises(ValueError):
            emissions([],bad,[(None,0)],fnorm)
        with self.assertRaises(ValueError):
            emissions([],bad,[],fnorm)

    def test_loose(self):
        a,b = ["ist"],["ist","also"]
        self.assertEqual(bounds([a,b],a,b),
                         dict(base=-1,separate=0,worst=-1,best=1,separate_attainable=0,rows=1))

    def test_range(self):
        words = [list(s) for n in range(3) for s in product("ab",repeat=n)]
        for a,b,x,y in product(words,repeat=4):
            c = bounds([a,b],x,y)
            self.assertLessEqual(c["worst"],c["separate"])
            self.assertLessEqual(c["separate"],c["best"])

    def test_actual_second_table(self):
        from extra_agreement import original
        for seq, n, exact in ((["A=B+C"],1,1), (["D=E+F","A=B+C"],2,1),
                              (["A=B+C","D=E+F"],2,1), (["A=B+C","A=B+C"],2,1),
                              (["A=B"],0,0), (["D=E+F"],1,0), ([],0,0)):
            text = original(seq)
            self.assertIn(f"that the readers produced: {n}; as the transcription {exact} ",text)

    def test_several(self):
        multi = [("m",("A",),"A",True,dict(text="B",same=True),None,True)]
        self.assertEqual(dict(emissions([],multi,[(None,0)],fnorm)),{("multi","separate"):1})
