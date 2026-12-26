import unittest

import numpy as np
from PIL import Image

from omission import data, fit, predict, scores, shape


class Omission(unittest.TestCase):
    def test_reflection(self):
        im = Image.new("L",(83,96),0)
        im.paste(255,(0,15,51,70))
        im.paste(255,(50,39,81,48))
        ma = shape(im)
        self.assertGreater(ma[0,0],0)
        self.assertLess(ma[0,0],ma[1,0])
        np.testing.assert_array_equal(ma,shape(im.transpose(Image.Transpose.FLIP_LEFT_RIGHT))[::-1])

    def test_equal_pair_weight(self):
        sm = {"a":[(1,11)],"b":[(2,12)],"c":[(2,13)],"d":[(1,42),(2,2)]*5,
              "e":[(2,3)],"f":[(2,10)],"g":[(2,11)]}
        (base,w),_ = data(sm,[("a","b"),("b","c"),("d","e"),("f","g")],("a","b"),1)
        self.assertAlmostEqual(base@w.ravel(),6)

    def test_fixed_absence_of_signal(self):
        z = np.zeros((2,2,4))
        w = np.full((2,1,1),.5)
        model = fit((z,w),(z,w))
        np.testing.assert_allclose(predict(model,z[0]),0,atol=1e-14)
        loss,correct,brier,conf = scores(np.array(0.),1)
        self.assertAlmostEqual(loss,np.log(2))
        self.assertEqual((correct,brier,conf),(.5,.25,.5))

    def test_rare_marker(self):
        z = np.zeros((2,2,4))
        w = np.full((2,1,1),.5)
        e = z.copy()
        e[1] = 2
        model = fit((z,w),(e,w))
        np.testing.assert_allclose(model[-1],.5)
        self.assertTrue(np.all(predict(model,z[0])[:,1]>-1))
        self.assertTrue(np.all(predict(model,e[1])[:,1]>1))


if __name__=="__main__":
    unittest.main()
