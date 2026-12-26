from itertools import product
import unittest

from accuracy_bounds import possible,scenarios,TOTAL


class Bounds(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(TOTAL,243)
        self.assertEqual({k:v["errors"] for k,v in scenarios().items()},dict(
            twenty_as_errors=[20,26],pairs_only=[14,26],neither_assumed=[0,26],
            garbled_unverified=[14,38],shared_errors_possible=[14,204]))

    def test_individual_assignments(self):
        cells = {"a":1,"b":2,"c":3}
        for labels in product((0,1,None), repeat=3):
            right,wrong = [{k for k,t in zip(cells,labels) if t==v} for v in (0,1)]
            fixed = [t for k,t in zip(cells,labels) for _ in range(cells[k])]
            observed = {sum(x) for x in product((0,1),repeat=sum(cells.values()))
                        if all(b is None or a==b for a,b in zip(x,fixed))}
            self.assertEqual(possible(cells,right,wrong),sorted(observed))

    def test_conflicts(self):
        for yes,no in ((["a"],["a"]),([],["b"])):
            with self.assertRaises(ValueError):
                possible({"a":1},yes,no)
