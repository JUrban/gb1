import unittest
from qwen71 import Runs


class Host(unittest.TestCase):
    def test_page_counts(self):
        c = Runs()
        c(24,"final","x",True,8,2)
        c(24,"final","x",True,3,3)
        c(41,"final","x",True,1,6)
        c(46,"final","x",False,1,1)
        self.assertEqual(c.summary()["final_x"],dict(
            runs=4,before=13,after=12,net=1,better=1,worse=1,tie=1,
            outside24=-5,pages_better=1,pages_worse=1,leave_page=[-5,6]))
