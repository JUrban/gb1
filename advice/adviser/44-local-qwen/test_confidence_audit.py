"""Artificial repeated targets, undeclared substitutions, insertions and ties."""
import unittest
from confidence_audit import declarations, events, probabilities


def change(src, dest, kind, sure):
    return {"from": src, "to": dest, "kind": kind, "sure": sure}


class Confidence(unittest.TestCase):
    def test_two_destinations(self):
        items = declarations([change("alt", "neu", "alt", 98), change("andere", "neu", "raw", 55)])
        a, b = events(["alt", "andere"], ["neu", "neu"], ["sehr", "neu"], items)
        self.assertEqual((a["category"], b["category"]), ("alt s90+", "alt s90+"))
        self.assertEqual((a["preferred_category"], b["preferred_category"]), ("alt s90+", "raw s50-74"))
        self.assertFalse(a["addressed"] or b["addressed"])
        self.assertTrue(a["collision"] and b["collision"])
        self.assertEqual((a["correct"], b["correct"]), (False, True))
        self.assertEqual((a["reversed_sure"], b["reversed_sure"]), (55, 55))

    def test_insertion_and_deletion(self):
        x, = events(["a"], ["a", "b"], ["a"], declarations([change("", "b", "raw", 90)]))
        self.assertEqual(x["kind"], "inserted")
        self.assertFalse(x["correct"] or x["addressed"])
        self.assertEqual(list(events(["a"], [], None, [])), [{"kind": "deleted"}])
        c, = events(["a"], ["b"], None, [])
        self.assertIsNone(c["correct"])
        self.assertIsNone(c["sure"])
        self.assertFalse(c["addressed"])

    def test_anchors(self):
        d = declarations([change("a", "b", "ending", 80)])
        for ref, exact in [(["b"], True), (["b", "b"], False), (None, False), (["z"], True)]:
            x, = events(["a"], ["b"], ref, d)
            self.assertEqual(x["addressed"], exact)
        x, = events(["a"], ["b"], ["b"], 2*d)
        self.assertFalse(x["addressed"])
        with self.assertRaises(ValueError):
            declarations([change("a", "b", "alt", True)])

    def test_brier(self):
        self.assertEqual(probabilities([]), {"n": 0})
        r = probabilities([(True, .8, .5), (False, .4, .5)])
        self.assertEqual(r["hits"], 1)
        self.assertEqual(r["raw"], dict(mean=.6, brier=.1))
        self.assertEqual(r["table"]["brier"], .25)

    def test_population(self):
        from confidence_audit import summarize
        cal = {"categories": {}, "kinds": {}, "overall": .99995}
        d = declarations([change("a", "b", "raw", 90)])
        data = list(events(["a"], ["b"], ["b"], d))*20
        data += list(events(["a"], ["b"], ["a"], []))
        data += list(events(["a"], ["b"], None, d))
        data += list(events(["a"], [], None, []))
        result = summarize(data, cal)
        self.assertTrue(result["qualified"])
        self.assertEqual(result["counts"]["emitted"], 22)
        self.assertEqual(result["counts"]["deleted"], 1)
        self.assertEqual(result["counts"]["scored"], 21)
        self.assertEqual(result["counts"]["scored_undeclared"], 1)
        for k in ("paired", "raw_90", "anchored"):
            self.assertEqual(result[k]["n"], 20)
        self.assertFalse(summarize(data[1:], cal)["qualified"])
