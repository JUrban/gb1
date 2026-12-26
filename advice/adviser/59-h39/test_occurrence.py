import unittest

from occurrence import classify, corroboration
from items import MARK
from prior import decide, position


class Occurrence(unittest.TestCase):
    def test_overlap_is_not_a_unique_row(self):
        rows = [{"lm_text":s} for s in ("eine lange Frage","die lange Antwort","kurz")]
        self.assertEqual(corroboration("lange "+MARK,rows,0),"tie")
        self.assertEqual(corroboration("eine lange "+MARK,rows,0),"unique")
        self.assertEqual(corroboration("eine lange "+MARK,rows,1),"below_best")
        self.assertEqual(corroboration("lange "+MARK,rows,2),"zero")

    def test_spelling_elsewhere(self):
        row = ("die","formeln","und","die","formel")
        j,b = position("die [HERE] und die formel",row)
        vote = decide(j,("Formel","Formeln"),row)
        self.assertEqual(classify("A",vote,b),"different_here")
        self.assertEqual(classify("B",vote,b),"forced_both")
        self.assertEqual(classify("B","ambiguous",False),"unresolved")
