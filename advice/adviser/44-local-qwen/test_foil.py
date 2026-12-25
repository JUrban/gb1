import unittest
from foil import shuffled
from foil_score import confirmations
from summary import compare


class FoilTests(unittest.TestCase):
    def test_derangement(self):
        for size in range(2, 33):
            ids = list(range(size))
            self.assertCountEqual(shuffled(ids), ids)
            for original, wrong in zip(ids, shuffled(ids), strict=True):
                self.assertEqual((wrong-original) % size, size//2)
        with self.assertRaises(ValueError):
            shuffled([0])

    def test_check_intersection_is_by_row_and_counts_duplicates(self):
        record = dict(word="zeichen", sure=90, verdict="confirmed", seen="same bow", to="")
        a = dict(a=dict(checks=[record, record]), b=dict(checks=[dict(record, sure=60)]))
        b = dict(a=dict(checks=[dict(record, seen="same point")]), c=dict(checks=[record]))
        self.assertEqual(confirmations(a).total(), 3)
        self.assertEqual(confirmations(a, 85).total(), 2)
        self.assertEqual((confirmations(a) & confirmations(b)).total(), 1)
        self.assertEqual((confirmations(a, full=True) & confirmations(b, full=True)).total(), 0)

    def test_gross_changes(self):
        a = dict(one=3, two=0, three=1)
        b = dict(one=1, two=1, three=1)
        self.assertEqual(compare(a, b), dict(saved=1, helped=1, harmed=1, ties=1,
                                             gross_saved=2, gross_cost=1))
        with self.assertRaises(ValueError):
            compare(a, {})
