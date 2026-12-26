import unittest

from local_words import accept, positions


class Words(unittest.TestCase):
    def test_positions(self):
        self.assertEqual(positions([]),["0+"])
        self.assertEqual(positions(["a","b"]),["1","2","0+","1+","2+"])

    def test_candidates(self):
        item = dict(row="07",place="1",candidates=["wenn","und"],kind="sense",reason="test")
        args = ("forecast",8,{"07":["aber"]},{})
        def reply(seq):
            return dict(argument=["statement"]*6,forecasts=seq)
        body = accept(*args,reply([item]))
        self.assertEqual(body["forecasts"],"r07\t1\taber\twenn | und\tsense\ttest\n")
        for bad in ([item]*2,[dict(item,place="0")],[dict(item,reason="a\tb")],
                    [dict(item,candidates=["a|b"])]):
            self.assertRaises(ValueError,accept,*args,reply(bad))

    def test_all_forecasts_required_and_unsolicited_changes_permitted(self):
        a = dict(place="1+",verdict="open",new="x",certainty=50,ink="gap",argument="test")
        b = dict(a,place="1",new="es ist",verdict="change")
        args = ("ink",8,("07",["es"],{"1+"}),{})
        out = accept(*args,dict(decisions=[a,b]))
        self.assertIn("1+\topen\t\t50",out["decisions"])
        self.assertIn("1\tchange\tes ist",out["decisions"])
        for bad in ([],[b],[a,a],[a,dict(b,verdict="keep")],[dict(a,certainty=-2)]):
            self.assertRaises(ValueError,accept,*args,dict(decisions=bad))
