"""Small counterexamples for support, denominators, and exact comparison rules."""
from fractions import Fraction as F
import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
import json

import support as s
from test_confidence_audit import change


MODEL = {"groups": {"supported": {"ratio": [3, 4]}, "unsupported": {"ratio": [1, 4]}},
         "constant": [1, 2]}
CAL = dict(overall=.7, kinds={}, categories={})


class Support(unittest.TestCase):
    def test_exact_partner(self):
        items = [change("alt", "neu", "alt", 80)]
        def event(short):
            e, = s.edited("a alt b", "a neu b", short, "a neu b", items, 7)
            return e
        self.assertTrue(event("anders a neu b")["supported"])
        self.assertFalse(event("a neu neu b")["supported"])
        self.assertFalse(event("a neu neu b")["kept"])
        self.assertFalse(event("a alt b")["supported"])
        self.assertTrue(event("a alt b")["kept"])
        self.assertTrue(event("a neu b")["addressed"])

    def test_accounting(self):
        events = list(s.edited("a", "a b", "a b", "a b", [change("", "b", "raw", 55)], 4))
        events += list(s.edited("a", "b", "a", None, [], 5))
        events += list(s.edited("a b", "a", "a", "a", [], 6))
        events += list(s.edited("a", "b", "a", "b", [], 7))
        counts, paired = s.count(events, CAL)
        self.assertEqual(len(paired), 1)
        self.assertEqual(counts["counts"]["deleted"], 1)
        unsupported = counts["support"]["unsupported"]
        self.assertEqual((unsupported["unscored"], unsupported["undeclared"], unsupported["n"]), (1, 2, 0))
        self.assertEqual(s.fit_parameters(paired)["unsupported"]["ratio"], [1, 2])
        self.assertEqual(s.fit_parameters(paired)["supported"]["ratio"], [2, 3])
        self.assertFalse(s.report([], MODEL, CAL)["qualified"])

    def test_brier_on_pages(self):
        events = [dict(page=p, category="alt", correct=ok, supported=ok, sure=75)
                  for p, ok in [(3, True), (3, True), (4, False)]]
        report = s.report(events, MODEL, CAL, (1, 2, 3, 4))
        self.assertEqual(report["scores"]["short"]["brier"], .0625)
        self.assertEqual(report["scores"]["constant"]["brier"], .25)
        self.assertEqual(report["vs_constant"]["ci95"], [.1875, .1875])
        self.assertGreater(report["vs_constant"]["redraws"], 0)
        self.assertFalse(report["qualified"])
        with self.assertRaises(ValueError):
            s.report(events, MODEL, CAL, (1, 2, 3))

    def test_isolated_fold(self):
        rows = [dict(line=1, lm_text="a", text="b"), dict(line=2, lm_text="c", text="e", approx=True)]
        choices = {(8, 1): dict(first="a", forward="b"), (8, 2): dict(first="c", forward="c")}
        page = dict(calls=[dict(status="read"), dict(status="length")], rows={
            "01": dict(strict="b", changes=[change("a", "b", "raw", 55)]),
            "02": dict(strict="d", changes=[change("c", "d", "raw", 80)])})
        with TemporaryDirectory() as d:
            base = Path(d)
            (base/"pages").mkdir()
            (base/"counts.json").write_text("{}")
            (base/"pages/p008.json").write_text(json.dumps(page))
            rank = (None, choices, {"forward": {"failed": 0}})
            with (patch.object(s.fold, "evaluate", return_value={}),
                  patch.object(s.fold.short, "rank", return_value=rank),
                  patch.object(s.fold.short, "records", return_value=[(8, rows, None)])):
                result = s.test_fold(base, base, base, base)
            self.assertEqual(result["fallbacks"], dict(short=0, full=1))
            self.assertEqual(result["main"]["hits"], 1)
            self.assertEqual(result["main"]["n"], 1)
            self.assertEqual(result["main"]["scores"]["short"]["mean"], 17/32)
            self.assertEqual(result["coverage"]["unsupported"]["unscored"], 1)

    def test_thresholds(self):
        groups = dict(supported=dict(n=20, hits=12), unsupported=dict(n=20, hits=9))
        loss = dict(short=F(19,100), constant=F(1,5), raw=F(1,5), table=F(1,5))
        self.assertTrue(s.qualify(40, 21, groups, F(25,40), loss))
        self.assertFalse(s.qualify(40, 21, groups, F(25,40)+F(1,10**9), loss))
        self.assertFalse(s.qualify(40, 21, groups, F(25,40), dict(loss, raw=F(1,5)-F(1,10**9))))
        groups["supported"]["hits"] = 11
        self.assertFalse(s.qualify(40, 20, groups, F(20,40), loss))


if __name__ == "__main__":
    unittest.main()
