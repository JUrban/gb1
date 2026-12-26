"""Exhaustive tiny cases against the worker's scorer and ordinary distance."""

import sys
import unittest
from itertools import product
from pathlib import Path

from ceiling65 import minimum, probe

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
from score1927 import pieces


def reference_score(r, h, opts):
    if opts["excerpt"]:
        return pieces(r, h, opts["cuts"], opts["gap"])[0]
    d = list(range(len(h) + 1))
    for x in r:
        prev = d
        d = [prev[0] + 1]
        for j, y in enumerate(h, 1):
            d.append(min(prev[j] + 1, d[-1] + 1, prev[j - 1] + (x != y)))
    return d[-1]


def strings(lo, hi):
    for n in range(lo, hi + 1):
        yield from product("ab", repeat=n)


def direct(r, h, opts):
    score = reference_score(r, h, opts)
    required = repair = 0
    for j in range(len(h)):

        def changed(word, j=j):
            return reference_score(r, (*h[:j], word, *h[j + 1 :]), opts)

        required |= (changed("?") > score) << j
        repair |= (min(changed(c) for c in "ab") < score) << j
    return score, required, repair


def enumerate_answers(r, h, sites, lo, hi, opts):
    replacements = list(strings(lo, hi))
    choices = [replacements if j in sites else [(w,)] for j, w in enumerate(h)]
    return min(
        reference_score(r, tuple(t for seg in turns for t in seg), opts)
        for turns in product(*choices)
    )


POLICIES = [
    {"excerpt": False, "cuts": 0, "gap": 15},
    {"excerpt": True, "cuts": 0, "gap": 15},
    {"excerpt": True, "cuts": 1, "gap": 2},
    {"excerpt": True, "cuts": 2, "gap": 1},
]


class TestCeiling(unittest.TestCase):
    def test_sites(self):
        for r, h, opts in product(strings(0, 3), strings(0, 4), POLICIES):
            self.assertEqual(probe(r, h, **opts), direct(r, h, opts), (r, h, opts))

    def test_joint(self):
        for r, h, opts in product(strings(0, 3), strings(0, 2), POLICIES):
            for bits in product([0, 1], repeat=len(h)):
                positions = {j for j, bit in enumerate(bits) if bit}
                for lo, hi in ((1, 1), (0, 1), (1, 2), (0, 2)):
                    self.assertEqual(
                        minimum(r, h, positions, lo, hi, **opts),
                        enumerate_answers(r, h, positions, lo, hi, opts),
                        (r, h, positions, lo, hi, opts),
                    )

    def test_jump_built_with_two_words(self):
        r = tuple("aaaabbbb")
        h = tuple("aaaa" + "c" * 14 + "bbbb")
        opts = {"excerpt": True, "cuts": 2, "gap": 15}
        # Skip one extra true word with the 14 fillers and pay for that
        # omission. An added filler allows a jump over just the fillers.
        self.assertEqual(reference_score(r, h, opts), 1)
        for i in (4, 11, 17):
            self.assertEqual(minimum(r, h, {i}, 1, 1, **opts), 1)
            self.assertEqual(minimum(r, h, {i}, 1, 2, **opts), 0)
            self.assertEqual(
                reference_score(r, h[:i] + ("x", "y") + h[i + 1 :], opts), 0
            )

    def test_individual_vs_joint(self):
        # Two possible substitutions for one extra word position, but only
        # one improvement is possible from these two sites together.
        r, h = tuple("a"), tuple("bb")
        self.assertEqual(probe(r, h), (2, 0, 3))
        self.assertEqual(minimum(r, h, {0, 1}), 1)
        self.assertEqual(minimum(r, h, {0, 1}, 0, 2), 0)
        self.assertEqual(probe(tuple("a"), tuple("aa")), (1, 0, 0))

    def test_bad_slots(self):
        with self.assertRaises(ValueError):
            minimum([], [], {0})
        with self.assertRaises(ValueError):
            probe([], [], cuts=1)


if __name__ == "__main__":
    unittest.main()
