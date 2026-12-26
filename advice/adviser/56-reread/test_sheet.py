from pathlib import Path
import unittest
from unittest.mock import patch

import sheet as m
from search_coverage import table
from sheet_hits import exposure


class Sheet(unittest.TestCase):
    def test_supplement_groups(self):
        labels = dict(original=["a"],matched=list("abc"),shifted=list("acd"))
        self.assertEqual([exposure(labels,w) for w in "abcde"],
                         ["original","matched","matched_and_shifted","shifted","neither"])
        self.assertEqual(exposure(None,"c"),"no_request")

    def test_rounds_skip_duplicates(self):
        ranks = [list("abdf"),list("abceg"),list("aj")]
        self.assertEqual(m.select(["a"],ranks),list("bcjdef"))
        self.assertRaises(ValueError,m.select,["a"],[["a","b"]])

    def test_separate_sheet(self):
        prompt = "The last image is a gallery grid, read left to right then top to bottom. Labels in order: a."
        req = dict(images=[b"target",b"old"],prompt=prompt)
        more = list("bcdefg")
        bank = {w:[Path(w)] for w in more}
        with patch.object(m.look,"_prepared_file",side_effect=lambda f,p:p), \
             patch.object(m.look,"_gallery_sheet",return_value=b"new"):
            new = m.append(req,["a"],more,bank,Path("."))
            self.assertEqual(new["images"],[b"target",b"old",b"new"])
            self.assertEqual(req["images"],[b"target",b"old"])
            self.assertIn("b, c, d, e, f, g.",new["prompt"])
            self.assertRaises(ValueError,m.append,req,["a"],list("abcdef"),bank,Path("."))
            self.assertRaises(ValueError,m.append,req,["b"],more,bank,Path("."))
            self.assertRaises(ValueError,m.append,req,["z"],more,bank,Path("."))

    def test_original_prefix(self):
        q = dict(page=8,control=1,rows=["01"],labels=dict(original=["a"],matched=list("ab"),shifted=list("ac")),
                 matched=[["b"]],shifted=[["c"]])
        queries = [q,dict(q,rows=["03"],control=0)]
        self.assertEqual(table(queries,1)[1]["matched_replaced"],2)
        q["labels"]["matched"].reverse()
        self.assertRaises(ValueError,table,queries,1)
