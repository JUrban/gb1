"""Invented answers only. Compare the row criterion and whole-question assignment."""
import unittest
from planted import judge


def fixture(labels, votes):
    key = [dict(q=1,row=f"x{i:02d}",truth=t,judge="j1",refs_both=True) for i,t in enumerate(labels,1)]
    text = "\n".join(f"q1\tx{i:02d}\t{v}\t{c}\texample" for i,(v,c) in enumerate(votes,1))
    return key, text


class Planted(unittest.TestCase):
    def test_conflict(self):
        for labels in ("AAAAB", "AAAAAB", "BBBBBA"):
            key, text = fixture(labels, [(t,60) for t in labels])
            d = judge(key, [("j1",text)])
            self.assertTrue(d["gate"])
            self.assertEqual(d["totals"]["correct_overruled"], 1)
            self.assertEqual(d["totals"]["pooled_wrong"], 1)

    def test_other(self):
        key, text = fixture("AAB", [("A",59),("?",0),("other",90)])
        d = judge(key, [("j1",text)])
        self.assertTrue(d["gate"])
        self.assertFalse(d["meets_coverage_prediction"])
        self.assertEqual(d["right_among_explicit_including_other"],[1,2])
        self.assertFalse(d["totals"]["promoted"])

    def test_bad_rows(self):
        key, text = fixture("A", [("A",60)])
        for group in [[("j1",text)]*2, [("j2",text)], [], [("j1",text.replace("60","6.0"))],
                      [("j1",text.replace("60","101"))]]:
            with self.assertRaises(ValueError):
                judge(key,group)
