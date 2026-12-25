"""Cross-check every cheapest alignment on synthetic strings."""
from itertools import product
from unittest import TestCase

from rival import contests, fixed


def brute(x, y):
    def paths(i, j, score, partners):
        if i == len(x) and j == len(y):
            yield score, partners
        if i < len(x) and j < len(y):
            yield from paths(i+1, j+1, score+(x[i] != y[j]), partners+[y[j]])
        if i < len(x):
            yield from paths(i+1, j, score+1, partners+[None])
        if j < len(y):
            yield from paths(i, j+1, score+1, partners)

    all_paths = list(paths(0, 0, 0, []))
    best = min(d for d, _ in all_paths)
    matches = zip(*(z for d, z in all_paths if d == best))
    return [c[0] if len(set(c)) == 1 else None for c in matches]


class RivalTest(TestCase):
    def test_all_alignments(self):
        rows = [list(z) for n in range(5) for z in product("ab", repeat=n)]
        for x in rows:
            for y in rows:
                self.assertEqual(fixed(x, y), brute(x, y))

    def test_votes(self):
        base = ["ein", "b", "¤"]
        votes = [base, ["eine", "b", "¤"], ["eine", "b", "¤"], ["eine", "b", "P"]]
        self.assertEqual(contests(base, votes), [dict(i=0, rival="eine", support=2, kept=1, rank=1)])
        self.assertEqual(contests(["a", "b"], [["b", "a"]]), [])
        self.assertEqual(fixed(["a"], ["b", "b"]), ["b"])

    def test_tie_breaks(self):
        self.assertEqual(contests(["a"], [["z"], ["x"]])[0]["rival"], "z")
