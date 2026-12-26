from itertools import product
import unittest

import numpy as np

from verify68 import forward, stable


class Verify(unittest.TestCase):
    def test_ctc_against_all_paths(self):
        p = np.array([[.2,.3,.5],[.4,.1,.5],[.2,.6,.2],[.6,.2,.2]])
        for t in (1,2,3,4):
            for target in ([1],[2,1],[1,1],[1,2,1]):
                expected = 0.
                for path in product(range(3),repeat=t):
                    observed = [a for i,a in enumerate(path) if a and (not i or path[i-1]!=a)]
                    if observed==target:
                        expected += np.prod([p[i,a] for i,a in enumerate(path)])
                self.assertAlmostEqual(np.exp(forward(np.log(p[:t]),target)),expected)

    def test_requires_both(self):
        for x,y in product(("a","b","no_side"),repeat=2):
            self.assertEqual(stable(x,y),x if x==y else "no_side")
