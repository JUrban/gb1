from pathlib import Path
import tempfile
import unittest

from word_pass import PAIRS, prompt, spots
from proof_pass import THIRD, TEXT, LOOK


class Forecast(unittest.TestCase):
    def test_fourth_reader(self):
        for name,pages in PAIRS.items():
            previous = set(TEXT[name]+TEXT[LOOK[name]]+TEXT[THIRD[name]])
            self.assertTrue(previous.isdisjoint(pages))
        self.assertNotIn("one word in seven",prompt())

    def test_full_address(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            rows = [dict(row=7,toks=["ab","cd"])]
            first = root/"forecasts.tsv"
            line = "r07\t2\tcd\tist | hat\tsense\tmeaning\n"
            insert = "r07\t0+\t\tes\tmissing\tsubject\n"
            for bad in [line*2,line.replace("cd","ab"),insert.replace("0+","3+"),line+"malformed\n"]:
                first.write_text(bad)
                self.assertRaises(ValueError,spots,root,rows,"forecasts")
            first.write_text(line+insert)
            keys = spots(root,rows,"forecasts")
            self.assertEqual(keys,{(7,2,False),(7,0,True)})
            last = root/"decisions.tsv"
            a = "r07\t2\tchange\tes ist\t85\tdot\tmeaning\n"
            b = "r07\t0+\topen\t\t60\tgap\tsubject\n"
            for bad in [a,a+b+b,(a+b).replace("85","8.5"),(a+b).replace("85","102")]:
                last.write_text(bad)
                self.assertRaises(ValueError,spots,root,rows,"decisions",keys)
            last.write_text(a+b)
            self.assertEqual(spots(root,rows,"decisions",keys),keys)
