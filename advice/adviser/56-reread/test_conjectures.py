import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import conjectures as c


class Conjectures(unittest.TestCase):
    def test_exact_offered(self):
        row = dict(line=2,greedy="nie",lm_text="so",
                   nbest=[dict(text=t) for t in "so a b c a d e f g h i".split()])
        self.assertEqual(c.offered(row),list("abcdefgh"))
        self.assertEqual(c.offered(dict(line=5)),[])

    def test_fallback(self):
        first = {"01":"die", "02":"so", "03":"ist"}
        text = {"1":dict(strict="das",best=""),"03":dict(strict="",best="war")}
        ink = {"03":dict(final="wird")}
        self.assertEqual(c.readings(first,[text,ink]),
                         {"01":("das",)*3,"02":("so",)*3,"03":("ist","war","wird")})

    def test_guesses(self):
        saved = c.tally("so ist",("es war","so ist","es ist"),2,1)
        self.assertEqual((saved["better_other"],saved["saved"],saved["extra_best"]),(1,2,1))
        self.assertEqual((saved["beyond_optical_text"],saved["extra_ink"]),(1,0))
        spoiled = c.tally("so",("so","ist","ist"),0,0)
        self.assertEqual((spoiled["worse_best"],spoiled["lost"],spoiled["extra_best"]),(1,1,0))
        tie = c.tally("so",("es","ist","es"),1,0)
        self.assertEqual(tie["tie_strict"],1)
        same = c.tally("so",("es","es","so"),1,1)
        self.assertEqual((same["distinct"],same["extra_ink"]),(0,1))

    def test_gate_before_reference(self):
        with tempfile.TemporaryDirectory() as td,patch.object(c,"projection") as project:
            root = Path(td)
            for mode in c.RUNS:
                with self.assertRaises((FileNotFoundError,ValueError)):
                    c.evaluate(root,root,root,mode)
            project.assert_not_called()
