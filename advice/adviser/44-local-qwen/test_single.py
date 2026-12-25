import unittest
from single import classify, design


class Single(unittest.TestCase):
    def setUp(self):
        self.cases = design([(("A", "1"), ("B", "2"), ("C", "3"))])

    def test_matched_and_missing(self):
        for supported, present, absent in (({0}, "correct", "neither"), ({1}, "wrong", "wrong"),
                                            ({0, 2}, "correct", "wrong"), ({0, 1, 2}, "competing", "competing")):
            votes = ["same" if c["offset"] in supported else "different" for c in self.cases]
            result = classify(self.cases, votes)
            self.assertEqual(result["present"][present], 3)
            self.assertEqual(result["absent"][absent], 3)

    def test_consistency(self):
        votes = ["same" if c["swap"] else "different" for c in self.cases]
        result = classify(self.cases, votes)
        self.assertEqual(result["present"]["neither"], 3)
        self.assertEqual(result["absent"]["neither"], 3)
        with self.assertRaises(ValueError):
            classify(self.cases[:-1], votes[:-1])
