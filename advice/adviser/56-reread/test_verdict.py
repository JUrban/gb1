import unittest

import verdict as m


class Verdict(unittest.TestCase):
    def test_require_proposal(self):
        for kinds in ([],["confirmed"],["confirmed","unsure"]):
            result = m.guarded(dict(checks=[dict(verdict=v) for v in kinds]),"a","b")
            self.assertEqual(result,"a")
        self.assertEqual(m.guarded(None,"a","b"),"a")
        for kind in ("corrected","reverted"):
            self.assertEqual(m.guarded(dict(checks=[dict(verdict="unsure"),dict(verdict=kind)]),"a","b"),"b")

    def test_gains_and_losses(self):
        def row(ref,before,after,changed):
            values = [before,after,before if changed else after]
            return dict(words=len(ref.split()),changed=changed,measures={
                k:m.word_edits(ref,v) for k,v in zip(m.NAMES,values,strict=True)})
        data = {(1,1):row("a","a","b",True),(2,1):row("a b","c d","a b",True),
                (3,1):row("a","a","a",False)}
        result = m.report(data)
        self.assertEqual(result["affected"]["rows"],2)
        self.assertEqual(result["guarded_vs_ink"]["delta"],1)
        self.assertEqual(result["guarded_vs_ink"]["saved"],1)
        self.assertEqual(result["guarded_vs_ink"]["spoiled_exact"],1)
