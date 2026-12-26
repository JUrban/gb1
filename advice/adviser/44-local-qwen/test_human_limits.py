from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb
from unittest import TestCase
from human_limits import bounds, estimate, histogram


class HumanLimits(TestCase):
    def test_exact_draws(self):
        for a, b in product(range(6), range(5)):
            seen = Counter(5*sum(i < a for i in left)+4*sum(i < b for i in right)
                           for left in combinations(range(5), 2) for right in combinations(range(4), 2))
            self.assertEqual(histogram((5, 4), (a, b), 2), seen)

    def test_every_allocation(self):
        upper = bounds((63, 18))
        self.assertEqual(len(upper), len({63*a+18*b for a, b in product(range(11), repeat=2)}))
        for a, b in product(range(64), range(19)):
            events = histogram((63, 18), (a, b), 10)
            self.assertEqual(events.total(), comb(63, 10)*comb(18, 10))
            missed = sum(n for s, n in events.items() if upper[s]["upper"] < a+b)
            self.assertLessEqual(missed*20, events.total())
        self.assertEqual(upper[810]["upper"], 81)

    def test_all_confirmed(self):
        seen = estimate(0, 0)
        self.assertEqual([seen[k]["upper"] for k in ("both_chain", "both_transcription", "joint")], [15, 3, 15])
        self.assertEqual(Fraction(seen["joint"]["at"]), Fraction(comb(48, 10), comb(63, 10)))
        self.assertEqual(Fraction(seen["joint"]["next"]), Fraction(comb(47, 10), comb(63, 10)))
        for x in (True, 1.0, -1, 11):
            with self.assertRaises(ValueError):
                estimate(0, x)
