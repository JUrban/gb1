import unittest
from ink_score import counts, hits, possible


class Reachability(unittest.TestCase):
    def test_exact_and_ambiguous(self):
        ref = ["eins", "eins"]
        self.assertEqual(len(hits(ref, ["eins"])), 1)
        self.assertEqual(possible(ref, ["eins"]), {0, 1})
        self.assertEqual(possible(ref, ["zwei"]), set())
        self.assertEqual(possible(["a", "b", "c"], ["c a b"]), {0, 1})

    def test_count_each_token_once(self):
        row = dict(replay="das erste", shift="das wort", narrow="das wort", wide="wort")
        report = counts("das wort", ["das erste", "das"], row)
        self.assertEqual(report["extra"], 1)
        self.assertEqual(report["extra_absent_from_row"], 1)
        self.assertEqual(report["extra_beyond_replay"], 1)
        self.assertEqual(report["extra_disjoint"], 1)
        self.assertEqual(report["rows_helped"], 1)

    def test_replay_is_a_separate_control(self):
        row = dict(replay="das wort", shift="das wort", narrow="das", wide="das")
        report = counts("das wort", ["das"], row)
        self.assertEqual(report["extra"], 1)
        self.assertEqual(report["extra_beyond_replay"], 0)
