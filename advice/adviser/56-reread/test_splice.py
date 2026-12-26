"""Cross-check prefix reuse, suffix joins and tie handling against direct PyTorch CTC."""
import itertools
from pathlib import Path
import subprocess
import tempfile
import unittest

import numpy as np
import torch

import splice as s


class Shared(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        lib = Path(tmp.name)/"search.so"
        subprocess.run(["g++","-Wall","-Wextra","-Werror","-O3","-std=c++17","-shared","-fPIC",
                        str(Path(__file__).with_name("splice.cpp")),"-o",str(lib)],check=True)
        cls.native = staticmethod(s.library(lib))

    def test_all_short_targets(self):
        # Deliberately allow the same letter on the word and either neighbour.
        # Test both a shared prefix and a word that is itself another prefix.
        opts = ["","a","b","aa","bb","ab","ba"," "]
        variants = [(None,a,b) for a,b in itertools.product(opts,repeat=2)]
        bank = ["a","aa","aaa","aab","ab","b","ba","bb"]
        gen = torch.Generator().manual_seed(8873)
        for t in (1,2,4,8,16):
            lp = torch.log_softmax(torch.randn(t,60,dtype=torch.float64,generator=gen),-1)
            actual = s.all_scores(self.native,lp,variants,bank)
            table = s.ref.candidate_matrix(bank)
            expected = np.stack([s.ref.score(lp,table,a,b).numpy() for _,a,b in variants])
            np.testing.assert_allclose(actual,expected,rtol=0,atol=1e-10)

    def test_guards(self):
        lp = torch.log_softmax(torch.zeros(8,60,dtype=torch.float64),-1)
        labels = ["ab","ac","ad","ae","af"]
        self.assertEqual(s.shortlist(self.native,lp,"",labels,2),labels)
        for rows in (lp[:0],lp[:1],lp-500,lp.repeat(300,1)):
            self.assertEqual(s.shortlist(self.native,rows,"",labels,2),labels)
        tiny = lp.repeat(30,1)
        self.assertEqual(s.shortlist(self.native,tiny,"",labels,2),labels)
        self.assertRaises(ValueError,s.verified_rank,self.native,lp,"",labels,0)

    def test_rank_and_placement(self):
        gen = torch.Generator().manual_seed(8877)
        labels = ["".join(w) for k in range(1,5) for w in itertools.product("abc",repeat=k)]
        for t,text in [(17,""),(31,"eine ¤ formel,"),(48,"„so war“ es .")]:
            lp = torch.log_softmax(torch.randn(t,60,generator=gen),-1)
            self.assertEqual(s.verified_rank(self.native,lp,text,labels),
                             s.ref.rank(lp,text,labels))

    def test_zero_probability(self):
        lp = torch.full((5,60),-torch.inf,dtype=torch.float64)
        lp[:,0] = 0
        self.assertEqual(s.verified_rank(self.native,lp,"",["a","b","ba"],limit=1),[])
