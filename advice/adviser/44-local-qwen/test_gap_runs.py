"""Independent full alignment enumeration, including every possible infix window."""
from collections import Counter, defaultdict
from itertools import product
import re
import unittest

from gap_runs import attainable, example, pool


def enumerate_paths(ref, hyp):
    if not ref or not hyp:
        yield "d"*len(ref) + "x"*len(hyp)
        return
    for edge, a, b in (("d", 1, 0), ("x", 0, 1), ("=" if ref[0] == hyp[0] else "s", 1, 1)):
        for path in enumerate_paths(ref[a:], hyp[b:]):
            yield edge + path


def by_counts(ref, hyp, infix):
    windows = (hyp[i:j] for i in range(len(hyp)+1) for j in range(i, len(hyp)+1)) if infix else (hyp,)
    choices = defaultdict(set)
    for window in windows:
        for path in enumerate_paths(ref, window):
            counts = Counter(path)
            runs = re.findall("dd+", path)
            key = counts["d"], counts["x"], counts["s"]
            choices[key].add((len(runs), sum(map(len, runs))))
    optimum = min(map(sum, choices))
    return {k: v for k, v in choices.items() if sum(k) == optimum}


class Runs(unittest.TestCase):
    def test_all_alignments(self):
        strings = ["".join(w) for n in range(4) for w in product("ab", repeat=n)]
        for ref, hyp, infix in product(strings, strings, [True, False]):
            expected = by_counts(ref, hyp, infix)
            e = sum(next(iter(expected)))
            for d in range(e+1):
                for x in range(e-d+1):
                    k = d, x, e-d-x
                    self.assertEqual(attainable(ref, hyp, *k, infix), expected.get(k, set()))

    def test_repeat(self):
        for infix in (False, True):
            self.assertEqual(attainable("abac", "a", 3, 0, 0, infix), {(1, 2), (1, 3)})
        self.assertEqual(pool(example())["possibilities"], [
            dict(runs=12, run_words=39, singletons=18), dict(runs=12, run_words=40, singletons=17)])

    def test_block_boundaries(self):
        block = dict(ref=["a"], hyp=[], missing=1, extra=0, substituted=0)
        self.assertEqual(pool([block, block])["possibilities"], [dict(runs=0, run_words=0, singletons=2)])
        with self.assertRaises(ValueError):
            pool([dict(block, extra=1)])
        with self.assertRaises(ValueError):
            pool([dict(block, missing=True)])


if __name__ == "__main__":
    unittest.main()
