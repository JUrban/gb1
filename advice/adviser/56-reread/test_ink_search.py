import itertools
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import torch

import ink_search as m


class Search(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)

    def test_only_displayed_words(self):
        page = "PAGE 008\n\nrow 01\n  raw   : er\n  first : (sie)\n  alt 2 : es ¤\n"
        self.assertEqual(m.vocabulary(page,8),{"er","sie","es"})
        self.assertRaises(ValueError,m.vocabulary,page+"  known : das\n",8)
        self.assertRaises(ValueError,m.vocabulary,page+"  injected : das\n",8)

    def test_slots(self):
        slots = {k:a+"wort"+b for k,a,b in m.slots("„die formel“ ¤ wird, noch")}
        self.assertEqual(slots[0,2],"„wort“ ¤ wird, noch")
        self.assertEqual(slots[1,2],"„die wort“ ¤ wird, noch")
        self.assertNotIn((3,5),slots)
        self.assertEqual(slots[3,3],"„die formel“ ¤ wort wird, noch")
        self.assertEqual(slots[5,5],"„die formel“ ¤ wird, noch wort")
        self.assertTrue(all(v.count("¤")==1 for v in slots.values()))

    def test_full_line_scores(self):
        rng = torch.Generator().manual_seed(268)
        lp = torch.log_softmax(torch.randn(26,60,dtype=torch.float64,generator=rng),-1)
        bank = ["a","aa","ist","grösser"]
        table = m.candidate_matrix(bank)
        for text in ("", "„ein satz“", "a, ¤ b."):
            for _,left,right in m.slots(text):
                v = m.score(lp,table,left,right,batch=3)
                for i,w in enumerate(bank):
                    ids = torch.tensor(m.encode(left+w+right))
                    loss = torch.nn.functional.ctc_loss(lp[:,None,:],ids,[len(lp)],[len(ids)],reduction="none")
                    self.assertAlmostEqual(v[i].item(),-loss.item(),places=9)

    def test_all_paths(self):
        lp = torch.full((4,60),-torch.inf,dtype=torch.float64)
        ids = [0,m.STOI["a"],m.STOI["b"]]
        lp[:,ids] = torch.log(torch.tensor([0.2,0.3,0.5],dtype=torch.float64))
        bank = ["a","b","aa","ab","ba","bb"]
        result = m.rank(lp,"",bank)
        self.assertEqual(len(result),len(bank))
        for record in result:
            mass = 0
            for path in itertools.product(ids,repeat=len(lp)):
                collapsed = [i for i,_ in itertools.groupby(path) if i]
                if collapsed==m.encode(record["word"]):
                    mass += m.math.exp(sum(lp[t,i].item() for t,i in enumerate(path)))
            self.assertAlmostEqual(m.math.log(mass),record["score"],places=7)
        self.assertEqual(m.rank(lp[:1],"",["aa"]),[])
        self.assertEqual(m.rank(lp,"a",["a"]),[])

    def test_missing_receipts(self):
        with tempfile.TemporaryDirectory() as td,patch.object(m,"ink") as requests:
            root = Path(td)
            with self.assertRaises((ValueError,FileNotFoundError)):
                m.packets(root,root,root)
            requests.assert_not_called()
