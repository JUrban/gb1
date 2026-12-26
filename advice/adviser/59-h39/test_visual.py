import unittest

from PIL import Image
import numpy as np
import torch

from physical import crop, fingerprint
from visual import match, gallery_score, region, text_pair, ctc_score


class Visual(unittest.TestCase):
    def test_strip_halves(self):
        pg = Image.new("L",(1400,320),255)
        self.assertEqual(len(list(crop(pg,(100,60,780,220)))),1)
        v = list(crop(pg,(100,60,900,220)))
        self.assertEqual(len(v),2)
        self.assertEqual(fingerprint(v),fingerprint([i.copy() for i in v]))

    def test_correlation(self):
        ink = np.zeros((96,60),dtype=np.float32)
        ink[38:45,4:57] = 1
        other = np.zeros_like(ink)
        other[20:76,28:35] = 1
        line = np.pad(ink,((0,0),(480,480)))
        self.assertGreater(match(line,ink,.5),.99)
        delta = gallery_score(line,[[ink],[other]],.5)
        self.assertGreater(delta,.7)
        self.assertEqual(gallery_score(line,[[other,ink],[ink]],.5),-delta)
        self.assertIsNone(gallery_score(line,[[other],[]],.5))
        self.assertLess(match(line,ink,.1),.01)

    def test_same_context(self):
        s = "[...] ab [HERE] cd"
        self.assertTrue(0<region(s)<1)
        a,b = text_pair(s,["und","in"])
        self.assertNotEqual(a,b)
        self.assertEqual([b,a],text_pair(s,["in","und"]))

    def test_marginalization(self):
        lp = torch.log_softmax(torch.tensor([[0.,1.,-2.],[1.,0.,0.]]),dim=1)
        self.assertGreater(ctc_score(lp,[[1],[2]]),0)
        self.assertAlmostEqual(ctc_score(lp,[[1],[2]]),-ctc_score(lp,[[2],[1]]))
        self.assertIsNone(ctc_score(lp,[[1,1],[2]]))


if __name__=="__main__":
    unittest.main()
