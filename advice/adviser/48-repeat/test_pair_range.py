"""Compare the range calculation with enumeration on invented symbols."""
from collections import Counter
from fractions import Fraction
from itertools import product
import json
import unittest

from pair_range import F, Item, report

X = Item(F.symbols("$a+b=c$"), True)
Y = Item(F.symbols("$a+b=c$"), False)
Z = Item(F.symbols("$p$"), None)


def paths(a, b, cost=Fraction(), hits=()):
    if not a or not b:
        yield cost+len(a)+len(b), hits
        return
    yield from paths(a[1:], b, cost+1, hits)
    yield from paths(a, b[1:], cost+1, hits)
    # The only two symbol sequences in this exercise have nothing in common.
    same = a[0].symbols == b[0].symbols
    more = ((a[0].same, b[0].same),) if same and a[0] != Z else ()
    yield from paths(a[1:], b[1:], cost+int(not same), hits+more)


def exhaustive():
    seqs = [x for n in range(4) for x in product((X,Y,Z), repeat=n)]
    c = Counter()
    for a, b in product(seqs, repeat=2):
        result = report(a, b)
        options = list(paths(a, b))
        best = min(v for v, _ in options)
        valid = [h for v, h in options if v == best]
        if len(valid) != result["paths"] or Fraction(result["cost"]) != best:
            raise ValueError("Lost an optimal path")
        different = hidden = False
        for s, indices in (("left", [0]), ("right", [1]), ("pooled", [0,1])):
            for label, flag in (("agreed", True), ("doubtful", False), ("all", None)):
                scores = [sum(flag is None or pair[i] is flag for pair in solution for i in indices) for solution in valid]
                obj = result["counts"][s][label]
                if (min(scores), max(scores)) != (obj["low"], obj["high"]):
                    raise ValueError("Wrong bound")
                if label != "all" and min(scores) != max(scores):
                    different = True
                    hidden |= obj["original"] == obj["reverse"]
        c.update(pairs=1, multiple=int(len(valid)>1), class_range=int(different),
                 missed_by_both_directions=int(hidden))
    return c


class FormulaRanges(unittest.TestCase):
    def test_middle(self):
        r = report([X,Y,X], [X])
        self.assertEqual(r["paths"], 3)
        self.assertEqual(r["counts"]["left"]["agreed"], dict(n=2, low=0, high=1, original=1, reverse=1))
        self.assertEqual(r["counts"]["pooled"]["all"]["low"], 2)

    def test_cost_and_missing_flag(self):
        a = Item(F.symbols("$a+b=d$"), None)
        r = report([X, a], [X, a, a])
        self.assertEqual(r["counts"]["right"]["unknown"]["n"], 2)
        self.assertEqual(report([X], [a])["cost"], "1/5")
        with self.assertRaises(ValueError):
            Item(("a",), 1)
        with self.assertRaises(ValueError):
            Item((), True)

    def test_enumerated(self):
        self.assertEqual(exhaustive()["pairs"], 1600)


if __name__ == "__main__":
    print(json.dumps(exhaustive(), indent=2))
