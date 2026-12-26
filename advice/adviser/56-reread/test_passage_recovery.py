from collections import Counter
import unittest

from passage_recovery import trajectory


class Recovery(unittest.TestCase):
    def test_change_of_word_is_a_gain_and_loss(self):
        c = Counter()
        trajectory(c,list("abc"),dict(draft=["a"],strict=["b"],ink=["b"]),{"c":"page"})
        self.assertEqual(c["total"],2)
        self.assertEqual((c["shared_draft_ink"],c["beyond_draft"],c["dropped_from_draft"]),(0,1,1))
        self.assertEqual((c["dropped_after_strict"],c["beyond_strict"]),(0,0))

    def test_repeated_copies(self):
        c = Counter()
        trajectory(c,list("aa"),dict(draft=["a"],strict=[],ink=["a","a"]),{})
        self.assertEqual((c["total"],c["shared_draft_ink"],c["beyond_draft"]),(2,1,1))
        self.assertEqual(c["beyond_strict"],2)

    def test_tied_match(self):
        c = Counter()
        trajectory(c,list("ab"),dict(draft=list("ba"),strict=[],ink=list("ab")),{})
        self.assertEqual(c["ambiguous"],2)
        self.assertEqual((c["draft_low"],c["draft_high"]),(0,2))
        self.assertEqual(c["beyond_draft"],0)


if __name__=="__main__":
    unittest.main()
