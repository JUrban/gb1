import unittest
from itertools import product

from cases53 import Case, changes, choose, forced, select
from measure53 import contrasts, no_target


def brute(ref, hyp):
    """Enumerate edit paths, including suboptimal ones."""

    def paths(i, j, ix, cost):
        if i == len(ref) and j == len(hyp):
            yield cost, ix
        if i < len(ref):
            yield from paths(i + 1, j, ix + [None], cost + 1)
        if j < len(hyp):
            yield from paths(i, j + 1, ix, cost + 1)
        if i < len(ref) and j < len(hyp):
            yield from paths(i + 1, j + 1, ix + [j], cost + (ref[i] != hyp[j]))

    rows = list(paths(0, 0, [], 0))
    best = min(c for c, _ in rows)
    opt = [ix for c, ix in rows if c == best]
    return [v[0] if len(set(v)) == 1 else None for v in zip(*opt, strict=True)]


def record(p):
    return {"name": str(p), "page": p}


class Check(unittest.TestCase):
    def test_all_paths(self):
        strings = [x for n in range(5) for x in product("ab", repeat=n)]
        for a, b in product(strings, repeat=2):
            self.assertEqual(list(forced(a, b)), brute(a, b), (a, b))

    def test_populations(self):
        self.assertEqual(
            list(changes("abcd", "ebgd", "afge")),
            [
                (0, "repair", "e"),
                (1, "residual", "f"),
                (2, "residual", "g"),
                (3, "residual", "e"),
            ],
        )
        self.assertEqual(list(changes("aa", "bc", "a")), [])
        self.assertEqual(list(changes(["a1", "b"], ["a", "b2"], ["a1", "b"])), [])

    def test_symmetric_design(self):
        # The top pair 1 and 2 blocks the selection of another right crop.
        bank = {
            (0, "b"): [record(2), record(1)],
            (0, "a"): [record(1), record(3), record(4)],
        }
        self.assertEqual(
            [r["page"] for r in select(bank[0, "a"], bank[0, "b"], False)], [1, 2]
        )
        self.assertFalse(select([record(1)], [record(1)], False))
        self.assertFalse(select([record(1)], [record(2), record(3), record(4)], True))
        target = {"x": record(5)}
        self.assertEqual(
            choose("x", ("a", "b"), 0, bank, target, True), ("3", "2", "4", "1")
        )
        self.assertEqual(
            choose("x", ("b", "a"), 0, bank, target, True), ("2", "3", "1", "4")
        )
        with self.assertRaises(ValueError):
            choose("x", ("b", "a"), 0, bank, {"x": record(4)}, True)

    def test_counts(self):
        cases = [
            Case("repair", 1, (), ("a", "b"), counts, False, None, (), ())
            for counts in ((0, 0), (2, 0), (10, 4), (2, 4))
        ]
        out = no_target(cases)
        self.assertEqual(out["four"], [1, 1, 2])
        self.assertEqual(out["presence"], [1, 0, 3])
        self.assertEqual(out["all"], [2, 1, 1])

    def test_swap(self):
        a = contrasts([(1, 2, -1), (-1, 2, 1), (0, 0, 0), (1, -2, 2)])
        self.assertEqual(a["original_order"], [1, 2, 1])
        self.assertEqual(a["fresh_order"], [2, 1, 1])
        self.assertEqual(a["original_x_opposite"], [[1, 1, 0], [1, 0, 0], [0, 0, 1]])
        self.assertEqual(a["fresh_x_opposite"], [[1, 1, 0], [1, 0, 0], [0, 0, 1]])
        self.assertEqual(a["original_x_fresh"], [[1, 1, 0], [1, 0, 0], [0, 0, 1]])
        self.assertEqual(contrasts([(1, 1, 1)])["original_order"], [0, 0, 1])
