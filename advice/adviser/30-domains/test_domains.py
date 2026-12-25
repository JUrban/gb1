import unittest
from itertools import product

import numpy as np

from domains import (
    binary_masks,
    counterexample,
    enumerate_models,
    equality,
    holds,
    unary_tables,
)


def scalar(rel, v):
    # Direct reading with explicit binders, complement and conjunction.
    a, b = rel["A"], rel["B"]
    d = range(len(a))
    return any(
        all(
            (a[x, x] or not a[y, y] or a[x, y] or not a[y, x])
            and (b[x, x] or not b[y, y] or rel[v[0]][x, y] or not rel[v[1]][y, x])
            for y in d
        )
        for x in d
    )


class Readings(unittest.TestCase):
    def test_domain_sizes(self):
        tables = unary_tables()
        self.assertEqual(tables["counts"][3]["82.10_false"], 12)
        bars = tables["bar_tests"][5]
        self.assertEqual(
            [s for s, n in bars.items() if n == 3], ["01011", "01110", "10001", "10100"]
        )

    def test_binders(self):
        tables = binary_masks(2)
        for letters in product("AB", repeat=2):
            v = "".join(letters)
            truth = holds(tables, v)
            self.assertEqual(len(truth), 256)
            for i, t in enumerate(truth):
                self.assertEqual(
                    bool(t), bool(scalar({k: m[i] for k, m in tables.items()}, v))
                )
        with self.assertRaises(ValueError):
            enumerate_models(4)

    def test_cycle(self):
        for v in ["AA", "AB", "BA", "BB"]:
            for n in range(1, 5):
                m = counterexample(n, v)
                self.assertEqual(bool(m), n >= (2 if v == "BB" else 4))
                if m:
                    r = {
                        d: np.array([[int(c) for c in row] for row in rows])
                        for d, rows in m["relations"].items()
                    }
                    self.assertFalse(scalar(r, v))

    def test_scopes(self):
        for n in range(1, 6):
            self.assertEqual(
                equality(n), [2 if n == 1 else 0, 2**n - n - 2 if n >= 2 else 0, 0]
            )
