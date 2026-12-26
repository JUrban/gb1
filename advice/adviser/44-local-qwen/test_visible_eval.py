from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
import json
import unittest

from notebook_panels import pool
from transfer import order
import test_paired_adapter as sample
from visible_eval import evaluate, page, summarize


class Physical(unittest.TestCase):
    def setUp(self):
        self.fixture = sample.Adapter("test_cells")
        self.fixture.setUp()
        self.updated = deepcopy(self.fixture.diplomatic)
        self.updated["lines"][0]["text"] = "Foo $z$"

    def test_primary_exclusions_and_shift(self):
        counts = page(self.fixture.blobs(), self.updated)
        self.assertEqual(counts["first"]["gain"],1)
        self.assertEqual(counts["first"]["more"],1)
        self.assertEqual(counts["first"]["pages_more"],1)
        self.assertEqual(counts["context"]["loss"],1)
        self.assertEqual(counts["first_excluded"]["astra"],0)
        self.assertEqual(counts["unchanged"]["components"],1)
        self.assertEqual(counts["first_shifted"]["strict_matched"],0)
        self.assertNotIn("secret",json.dumps(counts))
        main = pool(dict.fromkeys(order(),self.fixture.run_page()))
        totals = summarize(dict.fromkeys(order(),counts),main)
        self.assertEqual(totals["1927"]["first"]["strict_matched"],110)
        self.assertEqual(totals["1934_audit"]["context"]["less"],3)
        main["1927"]["all"]["excluded"] += 1
        with self.assertRaises(ValueError):
            summarize(dict.fromkeys(order(),counts),main)

    def test_no_self_pairs(self):
        for rec in (self.fixture.diplomatic,self.updated):
            rec["lines"][0]["rows"] = [0,2]
        c = page(self.fixture.blobs(),self.updated)
        self.assertEqual(c["first_alone"]["components"],1)
        self.assertNotIn("first_shifted",c)
        self.assertNotIn("first_single",c)
        self.assertEqual(c["first_excluded"]["astra"],1)

    def test_edited_geometry(self):
        self.updated["lines"][0]["rows"] = [0,2]
        with self.assertRaises(ValueError):
            page(self.fixture.blobs(),self.updated)

    def test_inputs_before_comparison(self):
        p = Path(__file__).with_name("paired-counts.json")
        with patch("visible_eval.sources.scan",return_value={}),patch("visible_eval.gate.prepare") as g:
            with self.assertRaisesRegex(ValueError,"Source audit"):
                evaluate(p,p,p,p,p)
            g.assert_not_called()
