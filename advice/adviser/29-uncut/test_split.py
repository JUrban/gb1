import unittest
from collections import Counter

from split import combine, controls


class Split(unittest.TestCase):
    def test_duplicates(self):
        for t in range(6):
            result = combine(list("abcde"), list("baqfg"), t)
            self.assertEqual(len(result), 5)
        self.assertEqual(combine(list("abcde"), list("baqfg"), 3), list("abcqf"))

    def test_backoff(self):
        c = controls({"frage"}, Counter(frage=8, fragen=2, das=10, die=20))
        self.assertEqual(c["known_supported"], ["fragen"])
        self.assertEqual(c["known"], ["fragen", "die", "das"])
        self.assertEqual(c["common"], ["die", "das", "fragen"])
