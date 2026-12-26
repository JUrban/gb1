from fractions import Fraction
from unittest import TestCase
from h19_agreement import fixed
from h20_summary import qualifies, report


class Replication(TestCase):
    def test_exact_gate(self):
        for a in range(8):
            for b in range(8):
                for c in range(8):
                    for d in range(8):
                        n = a+b+c+d
                        result = fixed([[a, b], [c, d]])
                        if n > 20:
                            with self.assertRaises(ValueError):
                                qualifies(result, 20)
                            continue
                        expected = n >= 10 and (Fraction(a+d, n)-Fraction(a+b, n)*Fraction(a+c, n)
                                                -Fraction(c+d, n)*Fraction(b+d, n)) >= Fraction(1, 10)
                        self.assertEqual(qualifies(result, 20), expected)

    def test_rows(self):
        rows = [dict(kind="part" if i >= 51 else "different", fold=i % 3, cue="undecided",
                     sol="primary" if i < 32 else "secondary" if i < 51 else "undecided",
                     opus="primary" if i < 32 else "secondary") for i in range(81)]
        a = report(rows)
        self.assertTrue(a["primary_pass"])
        self.assertTrue(all(a["predictions"].values()))
        self.assertEqual(a["folds"]["0"]["n"], 27)
        self.assertEqual(a["groups"]["part"]["agreement"]["common_decisions"]["common"], 0)
        with self.assertRaises(ValueError):
            report(rows[1:])
