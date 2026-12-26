from itertools import product
import unittest

from serial_eval import compare, paired, qualifies


def row(i, rev, value):
    c = dict(seconds=1.5, timings=dict(cache_n=11), sha256=str((i,rev)),
             usage=dict(prompt_tokens=5, completion_tokens=1))
    return dict(page=i%16, row=i//16, reverse=rev, digest=str(i), index=0, call=c,
                answer=value, ceiling=64, condition="image")


class SerialComparison(unittest.TestCase):
    def test_decisions(self):
        for a,b,c,d in product(("rival", "draft", "unsure"),repeat=4):
            def pair(f,r):
                return {(0,0,k):row(0,k,v) for k,v in enumerate((f,r))}
            item = paired(pair(a,b),pair(c,d))
            self.assertEqual(item["different"],(a!=c)+(b!=d))
            self.assertEqual(item["direct"],int({a,c}=={"rival","draft"})+int({b,d}=={"rival","draft"}))
            self.assertEqual(item["different_edits"], (a==b=="rival") ^ (c==d=="rival"))

    def test_threshold(self):
        self.assertTrue(qualifies(8,4))
        self.assertFalse(qualifies(7,0))
        self.assertFalse(qualifies(20,5))

    def test_coverage_and_cost(self):
        old = [row(i,r,"draft") for i in range(170) for r in (False,True)]
        again = [dict(v, answer="rival") if i<8 else v for i,v in enumerate(old)]
        frozen = dict(answers=[old[:48],old[:48][::-1]], elapsed=[80,81])
        score = compare(frozen,old,again)
        self.assertTrue(score["qualified"])
        self.assertEqual(score["parallel"]["different_edits"],4)
        self.assertEqual(score["serial"]["calls"][1]["sum_request_seconds"],72)
        self.assertEqual(score["serial"]["calls"][1]["cache_tokens"],{"11":48})
        for changes in (dict(ceiling=256), dict(digest="wrong"), dict(call=None),
                        dict(call=dict(again[0]["call"],sha256="wrong"))):
            bad = [dict(again[0], **changes)]+again[1:]
            self.assertIn("withheld",compare(frozen,old,bad))
        with self.assertRaises(ValueError):
            compare(frozen,old,again[1:])

    def test_no_order(self):
        one = {(0,0,False):row(0,False,"draft")}
        with self.assertRaises(ValueError):
            paired(one,one)
