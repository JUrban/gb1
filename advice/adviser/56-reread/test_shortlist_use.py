"""Synthetic tests for the post hoc list-use checks."""
import unittest
from shortlist_use import agreement, gain, shared


class TestUse(unittest.TestCase):
    def test_exact_row(self):
        v = dict(parent="a",matched="b",shifted="b!",empty="c")
        self.assertEqual(shared(v),"a")
        self.assertEqual(agreement(v,"matched"),"alone")
        v["empty"] = "b"
        self.assertEqual(shared(v),"b")
        self.assertEqual(agreement(v,"matched"),"two")
        self.assertEqual(agreement(v,"shifted"),"alone")
        v["shifted"] = "b"
        self.assertEqual(agreement(v,"matched"),"all")

    def test_one_more_copy(self):
        v = dict(parent="und",empty="und und",matched="und und",shifted="und")
        self.assertEqual(gain(["und","und"],v,{}),{"empty+matched":1})
        self.assertEqual(gain(["und","und"],v,{"und":"page"}),{})
        self.assertRaises(ValueError,gain,["und","und"],dict(v,shifted=""),{})

    def test_different_gains(self):
        v = dict(parent="",empty="ja",matched="ja",shifted="nein")
        self.assertEqual(gain(["ja","nein"],v,{}),{"empty+matched":1,"shifted":1})
