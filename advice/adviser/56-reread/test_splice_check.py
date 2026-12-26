from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

import splice_check as s


class Equality(unittest.TestCase):
    def setUp(self):
        choice = dict(word="wort",score=-5.0,span=[0,1])
        row = dict(row="03",text="t",image="i",frames="f",ranked=[choice])
        self.obj = dict(weights=[],parents={},torch="1",cv2="1",queries=[dict(page=9,rows=[row])])

    def test_exact(self):
        other = deepcopy(self.obj)
        other["threads"] = 8
        self.assertEqual(s.compare(self.obj,other)["equal"],1)
        record = other["queries"][0]["rows"][0]
        record["ranked"][0]["span"] = [1,2]
        counts = s.compare(self.obj,other)
        self.assertEqual((counts["equal"],counts["identical_location"],counts["identical_word"]),(0,0,1))
        record["frames"] = "changed"
        self.assertEqual(s.compare(self.obj,other)["identical_frames"],0)
        record["text"] = "foreign"
        self.assertRaises(ValueError,s.compare,self.obj,other)

    def test_drop(self):
        other = deepcopy(self.obj)
        other["queries"][0]["rows"][0]["ranked"] = []
        self.assertEqual(s.compare(self.obj,other)["equal"],0)
        self.assertRaises(ValueError,s.compare,self.obj,dict(other,queries=[]))
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            with self.assertRaises((ValueError,FileNotFoundError)):
                s.evaluate(p,p,p)
