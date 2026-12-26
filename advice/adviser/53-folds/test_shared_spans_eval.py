from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import shared_spans as spans
import shared_spans_eval as testbed


class Audit(unittest.TestCase):
    def test_exact_gate(self):
        def stats(full=12,first=12,row=9,other=4,moves=0):
            return dict(main=dict(errors=dict(full=full,first=first,row=row,spans=7)),
                        main3=dict(errors=dict(full=8,first=8,spans=3)),
                        main4=dict(errors=dict(full=other,first=4,spans=4)),
                        all=dict(formulas=dict(spans=dict(added=0,removed=0,moved=moves))))
        self.assertTrue(testbed.qualifies(stats()))
        for kwargs in (dict(full=11),dict(first=11),dict(row=8),dict(other=3),dict(moves=1)):
            self.assertFalse(testbed.qualifies(stats(**kwargs)))

    def test_corrupt_text_fails_before_reference(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            spans.save_new(root/"readings.json",dict(records=[]))
            spans.save_new(root/"sealed.json",dict(sha256=spans.sha((root/"readings.json").read_bytes())))
            (root/"answers.sha256").write_text(spans.sha((root/"sealed.json").read_bytes()))
            with patch.object(testbed,"assemble",return_value=(dict(records=[1]),{},{})), \
                 patch.object(testbed.primary,"evaluate",side_effect=AssertionError):
                with self.assertRaisesRegex(ValueError,"derived"):
                    testbed.evaluate({},root,None,None)

    def test_agreed_spans_and_unscored_rows(self):
        expected = {(1,1):"b ist y",(1,2):"b ist x",(1,3):"a b"}
        full = {(1,1):"b ist z",(1,2):"b ist z",(1,3):"a b"}
        first = {(1,1):"b ist k",(1,2):"b ist z",(1,3):"a b"}
        base = {(1,1):"a ist y",(1,2):"a ist x",(1,3):"a"}
        strings = dict(optical=base,full=full,first=first)
        records = spans.derive(strings,{(1,1):False,(1,2):True,(1,3):True})
        data = testbed.measure([1],{k:v for k,v in expected.items() if k[1]!=3},strings,records)
        self.assertEqual(data["errors"],dict(optical=2,first=2,full=2,spans=1,row=2))
        self.assertEqual(data["edits"]["accepted"],4)
        self.assertEqual(data["edits"]["same_request_accepted"],3)
        self.assertEqual((data["rows"],data["scored"],data["words"]),(3,2,6))
        self.assertEqual(data["edits"]["scored_different"],1)
