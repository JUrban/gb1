import unittest

import numpy as np
from PIL import Image

from production import centres, experiment, profile, vote


class Production(unittest.TestCase):
    def test_vote(self):
        mu = np.array([[[0],[1]],[[2],[3]]])
        self.assertEqual(list(vote(np.array([[0],[3]]),mu)),[-1,1])
        self.assertEqual(list(vote(np.array([[1],[2]]),mu)),[0,0])

    def test_withhold_both_forms_and_page(self):
        pairs = [("a","b"),("b","c"),("d","e"),("f","g")]
        s = {k:[(1,1111),(2,i)] for i,k in enumerate("abcdefg")}
        np.testing.assert_array_equal(centres(s,pairs,("a","b"),1),[4,5])
        self.assertIsNone(centres(s,pairs[:-1],("a","b"),1))

    def test_rare_form(self):
        s = {}
        for stem in ["abc","def","ghi","jkl"]:
            s[stem] = [(1,np.zeros((2,96))),(2,np.zeros((2,96)))]
            s[stem+"n"] = [(3,np.ones((2,96)))]
        out = experiment(s,"n")
        self.assertEqual(out["shared"]["pairs"],0)
        self.assertEqual(out["panel"]["no_training"],4)
        for stem in ["abc","def","ghi","jkl"]:
            s[stem+"n"].append((4,np.ones((2,96))))
        out = experiment(s,"n")
        self.assertEqual(out["both"]["pairs"],4)
        self.assertEqual(out["shared"]["right"]["mean"],1)

    def test_blank(self):
        self.assertEqual(profile(Image.new("L",(75,96),0)).shape,(2,96))


if __name__=="__main__":
    unittest.main()
