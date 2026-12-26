from collections import Counter
import unittest

import native_score as m


class Scoring(unittest.TestCase):
    def test_strata(self):
        item = dict(page=2,rows=["02","03"],sizes=[[100,150,100,150],[120,170,113,160]])
        self.assertEqual(m.strata(dict(calls=[item])),{(2,"02"):"unreduced",(2,"03"):"reduced"})
        self.assertRaises(ValueError,m.strata,dict(calls=[item,item]))
        self.assertRaises(ValueError,m.strata,dict(calls=[dict(item,rows=["02"])]))

    def test_scoring(self):
        total = Counter()
        values = {a:"die formel" for a in m.NAMES}
        row = m.count(total,"die formel",dict(values,repeat="die"),{"die"})
        row2 = m.count(total,"die formel",dict(values,guided="die form"),{"die"})
        self.assertEqual((total["absent"],total["lexical"]),(2,4))
        self.assertEqual((total["repeat_low"],total["native_high"]),(1,2))
        result = m.report({(1,1):row,(2,1):row2})
        self.assertEqual(result["native_vs_repeat"]["saved"],1)
        self.assertEqual(result["guided_vs_native"]["spoiled_exact"],1)
        self.assertEqual(result["repeat_vs_previous"]["delta"],1)
