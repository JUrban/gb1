import unittest
from collation import contexts, decision


class Collation(unittest.TestCase):
    def test_alignment_and_rotations(self):
        rows = {(3, i): [w] for i, w in enumerate(["eins", "zwei", "¤", "vier", "fünf", "sechs"])}
        trials = list(contexts(rows))
        self.assertEqual(len(trials), 10)
        for actual, foil in zip(trials[::2], trials[1::2]):
            self.assertEqual(actual["prompt"], foil["prompt"])
            self.assertEqual(actual["i"], actual["source"])
            self.assertNotEqual(foil["i"], foil["source"])
        self.assertEqual([c["source"] for c in trials[1::2]], [3, 4, 5, 0, 1])

    def test_filter(self):
        answer = dict(word="ist", after=2, seen="hook", sure=80)
        self.assertEqual(decision(answer, 2), "accept")
        for change in (dict(word="xyz"), dict(sure=True), dict(after=-1), dict(after=3), dict(seen=" ")):
            self.assertEqual(decision(dict(answer, **change), 2), "invalid")
        self.assertEqual(decision(dict(answer, word=""), 2), "abstain")
        self.assertEqual(decision(dict(answer, sure=79), 2), "unsure")
