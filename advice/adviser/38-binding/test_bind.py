import unittest

from bind import distribution, families, generalise, least, order


class Cases(unittest.TestCase):
    def test_generalise(self):
        r = generalise()
        self.assertIn([(False, True), (False, True)], r["failures"])
        self.assertEqual(r["constant_antecedent_failures"], 0)

    def test_order(self):
        a = order(2)
        self.assertEqual(a["matrices"], 256)
        self.assertEqual(a["two_universals"], 0)
        self.assertGreater(a["universal_then_existential_vs_reversed"], 0)

    def test_distribute(self):
        for n in range(1, 5):
            r = distribution(n)["rules"]
            self.assertEqual(r["all_all"]["disagreements"], 0)
            self.assertEqual(r["any_any"]["disagreements"], 0)
            self.assertEqual(r["all_any"]["disagreements"], 3**n - 2 * 2**n + 1)
            self.assertEqual(r["any_all"]["disagreements"], 3**n - 2 * 2**n + 1)

    def test_definition(self):
        a = families(3)
        self.assertEqual(a["full"], a["singletons"])
        self.assertEqual(len(a["constants"]["extra"]), 6)
        self.assertTrue(a["one_test"]["failure_of_symmetry"])
        self.assertEqual(least(4, [(0, 1), (1, 0), (2, 3)])["Z"], [0, 1])
