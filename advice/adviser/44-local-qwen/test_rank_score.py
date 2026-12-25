"""Synthetic ordering tests for transferred coefficients."""
import unittest
from rank_score import rank


class RankingTest(unittest.TestCase):
    def test_decoder_score_and_length_bonus(self):
        beam = [dict(text="eins", score=-1), dict(text="zwei worte", score=-2)]
        choices, margin = rank(beam, [dict(logp=-2.0), dict(logp=-3.0)])
        self.assertEqual(choices, dict(first="eins", language="eins", combined="zwei worte"))
        self.assertEqual(margin, dict(language=1.0, combined=1.55))
        self.assertNotIn("llm", beam[0])

    def test_tie_break_and_missing_score(self):
        beam = [dict(text=s, score=-1) for s in ("eins", "zwei")]
        choices, margin = rank(beam, [dict(logp=-2.0001), dict(logp=-2.0)])
        self.assertEqual(choices["combined"], "eins")
        self.assertEqual(margin["language"], 0)
        with self.assertRaises(ValueError):
            rank(beam, [dict(logp=-2.0)])


if __name__ == "__main__":
    unittest.main()
