from itertools import product
from pathlib import Path
from unittest.mock import patch
import tempfile
import unittest

import compare as m


class Scores(unittest.TestCase):
    def test_edit_counts(self):
        vocab = [" ".join(w) for n in range(5) for w in product(["ab","x","¤"],repeat=n)]
        for a,b in product(vocab,vocab):
            v = m.word_edits(a,b)
            self.assertEqual(v["exact"],int(a==b))
        self.assertEqual(m.word_edits("a b c","a b")["missing"],1)
        self.assertEqual(m.word_edits("a b","a b c")["added"],1)
        self.assertEqual(m.word_edits("a b","b a")["sub"],2)

    def test_complete_row_merge_and_fallback(self):
        first = {"01":"es","02":"ab","03":"a","04":"¤ ."}
        a = {"1":dict(strict="ist",best="war"),"02":dict(strict="b")}
        b = {"01":dict(final="   "),"2":dict(final="z u"),"3":dict(final="er")}
        text,ink = m.two_pass(first,a,b)
        self.assertEqual(text,dict(first,**{"01":"ist","02":"b"}))
        self.assertEqual(ink,{"01":"ist","02":"z u","03":"er","04":"¤ ."})
        self.assertRaises(ValueError,m.canon,{"1":{},"01":{}})

    def test_reject_incomplete_before_collecting(self):
        with tempfile.TemporaryDirectory() as td,patch.object(m,"collect") as collect:
            d = Path(td)
            for mode in ("pilot","complete","fold2"):
                with self.assertRaises((FileNotFoundError,ValueError)):
                    m.evaluate(d,d,d,mode)
            collect.assert_not_called()

    def test_paired(self):
        def row(a,b):
            return dict(words=3,measures={"a":{"errors":a},"b":{"errors":b}})
        data = {(8,1):row(2,0),(8,2):row(0,1),(9,2):row(0,1)}
        result = m.paired(data,"a","b")
        for key in ["saved","lost","worse","spoiled_exact"]:
            self.assertEqual(result[key],2)
        for key in ["better","page_better","page_worse","made_exact"]:
            self.assertEqual(result[key],1)
        self.assertEqual(result["delta"],0)
        self.assertEqual(result["interval_pp"],[-16.667,33.333])

    def test_no_reserved_or_missing_pages(self):
        group = set(m.roster()[0][2])
        remainder = [p for pages in m.split_fold().values() for p in pages]
        self.assertEqual(len(remainder),20)
        self.assertTrue(set(remainder).isdisjoint(m.FIRST))
        self.assertEqual(set(remainder)|(set(m.FIRST)&group),group)
        for mode,n in (("pilot",12),("fold2",25),("complete",75)):
            pages,_ = m.panel(mode)
            self.assertEqual(len(set(pages)),n)
            self.assertTrue(set(pages).isdisjoint(m.RESERVED))
