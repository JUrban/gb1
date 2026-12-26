"""Check location sets, optional answer networks and rotations by enumeration."""

import unittest
from fractions import Fraction
from itertools import product

from gaps65 import anchored, gaps, optional_cost, score
from test_ceiling65 import reference_score, strings


def cost(ref, hyp):
    return reference_score(ref, hyp, {"excerpt": False})


def oracle(ref, hyp, choices):
    def fill(picks):
        return "".join(w + y for w, y in zip(picks, (*hyp, ""), strict=True))

    return min(cost(ref, fill(p)) for p in product(*[("", *v) for v in choices]))


class Gaps(unittest.TestCase):
    def test_improvements(self):
        for ref, hyp in product(strings(0, 4), repeat=2):
            base = cost(ref, hyp)
            for j, (found, fixed) in enumerate(
                zip(gaps(hyp, ref), anchored(hyp, ref), strict=True)
            ):
                actual = {x for x in "abc" if cost(ref, (*hyp[:j], x, *hyp[j:])) < base}
                self.assertEqual(actual, found)
                self.assertLessEqual(fixed, actual)

    def test_offers(self):
        for ref, hyp in product(strings(0, 3), strings(0, 2)):
            for opts in product((set(), {"a"}, {"b"}, {"a", "b"}), repeat=len(hyp) + 1):
                self.assertEqual(optional_cost(ref, hyp, opts), oracle(ref, hyp, opts))

    def test_rotation(self):
        for h, r, e in product(strings(0, 2), strings(0, 3), strings(0, 3)):
            d = gaps(h, r)
            e = gaps(h, e)
            s = score(list(r), list(h), e, d, cost(r, h))
            positions = matches = 0
            for k in range(len(e)):
                for u, v in zip(e[k:] + e[:k], d, strict=True):
                    positions += bool(u and v)
                    matches += bool(u & v)
            self.assertEqual(s["rotated_locations"], Fraction(positions, len(e)))
            self.assertEqual(s["rotated_spellings"], Fraction(matches, len(e)))
