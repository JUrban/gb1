from fractions import Fraction
from itertools import permutations, product
from unittest import TestCase

from h20_strata import conditional


def sample(a, b, side="A", cue="primary"):
    names = dict(p="primary", s="secondary", u="undecided")
    return [dict(chain=side, cue=cue, opus=names[x], sol=names[y])
            for x, y in zip(a, b, strict=True)]


class Strata(TestCase):
    def test_exact_enumeration(self):
        for a, b, c, d in product(product("ps", repeat=2), repeat=4):
            rows = sample(a, b) + sample(c, d, "B") + sample("spp", "sps", cue="undecided")
            got = conditional(rows + sample("up", "su"))
            hits = [sum(x == y for x, y in zip(a+c+tuple("spp"), i+j+k, strict=True))
                    for i, j, k in product(*(set(permutations(s)) for s in (b, d, "sps")))]
            observed = sum(row["sol"] == row["opus"] for row in rows)
            self.assertEqual((got["strata"], got["common"], got["matches"]), (3, 7, observed))
            self.assertEqual(got["assignments"], len(hits))
            self.assertEqual(got["expected"], round(sum(hits)/(7*len(hits)), 6))
            self.assertEqual(got["exact_upper"], str(Fraction(sum(x >= observed for x in hits), len(hits))))

    def test_cue_alone(self):
        groups = sample("pp", "pp") + sample("ss", "ss", cue="secondary")
        got = conditional(groups)
        self.assertEqual((got["expected"], got["excess"], got["variable"]), (1, 0, 0))
        self.assertIsNone(got["upper"])
        self.assertIsNone(conditional(sample("u", "u"))["expected"])
        with self.assertRaises(ValueError):
            conditional(sample("p", "p", side="C"))
