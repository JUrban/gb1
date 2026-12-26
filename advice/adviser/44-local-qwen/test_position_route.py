from copy import deepcopy
import unittest

from position_route import checked_overlap, replace, CONTROLS


class FixedNumbers(unittest.TestCase):
    def test_only_reversal(self):
        rows = {0:dict(first="a",forward="b",reverse="c",both="a")}
        out = replace(rows,{0:"d"})
        self.assertEqual(out,{0:dict(first="a",forward="b",reverse="d")})
        self.assertEqual(rows[0]["reverse"],"c")
        with self.assertRaises(ValueError):
            replace(rows,{1:"d"})

    def test_overlap(self):
        first = dict(keep=2,groups=[dict(page=p,order_changes=1) for p in (1,2,3)],
                     ranks={k:[0,1,2] for k in ("order_changes",*CONTROLS)})
        second = deepcopy(first)
        second["ranks"]["order_changes"] = [2,0,1]
        second["groups"][2]["order_changes"] = 2
        self.assertEqual(checked_overlap(first,second),1)
        second["groups"][0]["page"] = 3
        with self.assertRaises(ValueError):
            checked_overlap(first,second)
