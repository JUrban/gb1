from fractions import Fraction
from random import Random
from unittest import TestCase

from beam_diversity import distinct, pairs, select


class Lists(TestCase):
    def test_compact(self):
        self.assertEqual(distinct("wo .", ["wo.", " dort ", "dort", "Ä"]), ["wo .", "dort", "Ä"])
        self.assertEqual(pairs(["x", "x", "y"]), {("x", 1), ("x", 2), ("y", 1)})

    def test_fixed(self):
        for n in range(1, 31):
            options = select([["a"]]*n)
            self.assertEqual(options["cover"], options["top"])
            for ranks in options.values():
                self.assertEqual(ranks, sorted(set(ranks)))
                self.assertEqual(len(ranks), min(n, 9))
                self.assertEqual(ranks[:5], list(range(min(n, 5))))
                self.assertLess(ranks[-1], n)
        self.assertEqual(select([[]]*20)["spread"], [0, 1, 2, 3, 4, 7, 11, 15, 19])

    def test_gain(self):
        rnd = Random(4441)
        for _ in range(80):
            rows = [[rnd.choice("abcdef") for _ in range(rnd.randrange(9))] for _ in range(rnd.randint(10, 20))]
            def value(taken):
                all_words = set().union(*(pairs(rows[i]) for i in taken))
                return sum(Fraction(len(pairs(row) & all_words), j) for j, row in enumerate(rows, 1))
            ids = list(range(5))
            for _ in range(4):
                ids.append(max((i for i in range(len(rows)) if i not in ids), key=lambda i: value(ids+[i])))
            self.assertEqual(select(rows)["cover"], sorted(ids))
