from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"scripts"))
import h39_exchange_score as h
from check_totals import reconcile


class Totals(unittest.TestCase):
    def test_cells(self):
        names = ["A","B","neither"]
        key = {i:dict(draft="A",h39=x) for i,x in enumerate(names)}
        group = {"all":set(key)}
        ref = h.referee_by_subset(key,group)["all"]
        for votes in product(names,repeat=3):
            c = h.score(key,dict(enumerate(votes)),group)["all"]
            self.assertEqual(reconcile(ref,c),[[int(v==k) for k in names] for v in votes])
            with self.assertRaises(ValueError):
                reconcile(ref,dict(c,items=4))
