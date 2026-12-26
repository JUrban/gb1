import unittest

from overlap import agreement, comparison


class Overlap(unittest.TestCase):
    def test_denominators(self):
        cases = ["A","B","A","B","missing","unstable","other"]
        rivals = ["A","B","B","missing","B","unclear","other"]
        self.assertEqual(agreement(range(7),cases,rivals),dict(
            same=2,different=1,left_only=1,right_only=1,neither_decides=2))

    def test_same_support_and_page_removal(self):
        ids = range(7)
        inputs = ["AAABABA","AABBBAB","BABBBAA"]
        tables = [list(s) for s in inputs]
        for j in range(3):
            tables[j][j+4] = "missing"
        self.assertEqual(comparison(ids,*tables,[1,2,1,2,3,3,3]),dict(
            real_only=1,shift_only=0,both=2,neither=1,total=4,
            pages=2,net=1,omit_one_net=[0,1]))
        self.assertIsNone(comparison(ids,*tables,[1]*7)["omit_one_net"])
        self.assertEqual(comparison(ids,tables[0],tables[2],tables[1],[1]*7)["net"],-1)
