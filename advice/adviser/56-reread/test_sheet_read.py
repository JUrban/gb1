import unittest
from unittest.mock import patch

from compare import word_edits
from sheet_read import CountOnly, Client
from sheet_score import contrast


class SheetReading(unittest.TestCase):
    def test_sizing_never_generates(self):
        with patch.object(Client,"request") as http:
            server = CountOnly()
            self.assertRaises(ValueError,server.request,"/v1/chat/completions")
            http.assert_not_called()
            server.request("/v1/chat/completions/input_tokens")
            http.assert_called_once()

    def test_control_signs(self):
        outputs = dict(strict="a b",previous="a c",repeat="a c",matched="a b",shifted="x c")
        row = dict(words=2,measures={k:word_edits("a b",v) for k,v in outputs.items()})
        result = contrast({(1,1):row})
        self.assertEqual(result["matched_vs_shifted"]["delta"],-2)
        self.assertEqual(result["matched_vs_repeat"]["delta"],-1)
        self.assertEqual(result["shifted_vs_repeat"]["delta"],1)
        self.assertEqual(result["repeat_vs_previous"]["delta"],0)
