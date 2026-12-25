"""A reference-only change of order, with an explicit omission and two split rows."""
import unittest
from h10_cost import reorder53


class TestOrder(unittest.TestCase):
    def test_interrupted_rows(self):
        ordered = list("abcdefghijklmnopqrstu")
        rows = {0: ["before"], 18: list("jkl"), 19: list("ab"), 20: list("cdefghimno"),
                21: list("tupqrs"), 24: ["after"]}
        transcript = ordered[:2] + ["skip"] + ordered[2:]
        self.assertEqual(reorder53(rows, transcript), ["before"] + ordered + ["after"])
        for bad in (ordered, transcript*2, transcript[:-1]):
            with self.assertRaises((ValueError, AssertionError)):
                reorder53(rows, bad)
        with self.assertRaises((ValueError, AssertionError)):
            reorder53(rows | {18: list("jklm")}, transcript)
