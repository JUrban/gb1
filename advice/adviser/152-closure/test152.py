"""Checks for the masked selection, alphabet, decoder and actual photo replay."""

import unittest
from itertools import product

import numpy as np

import ink152 as ink
import score152 as s
from select152 import arity, f, material


class Check(unittest.TestCase):
    def test_mask(self):
        for form in ["(x)(x)A(x,x)", "(y)(x)A(a,b)"]:
            self.assertEqual(arity(f.mask(form)[0]), 2)
        self.assertEqual(arity(f.mask(r"(Ex)(y)(A(x)\vee B(y))")[0]), 2)
        self.assertEqual(arity(f.mask(r"(x)(Ey)(z)\alpha(x,y,z)")[0]), 3)
        for form in [
            "(x)(y)A(x)",
            "(x)(y)(A(x)→(z)B(y,z))",
            "(x)(y)A(x,y)→B(x,y)",
            "(x)(y)Sx(x,y)",
            "(x)(y)(A(x,y)",
            "(x)(y)(x=1)",
        ]:
            self.assertEqual(arity(f.mask(form)[0]), 0)

    def test_locations(self):
        cases, keys = material()
        targets = ink.targets(cases)
        gallery, names = ink.examples()
        photos = {v.photo for v in targets}
        self.assertFalse(photos & {v.photo for v in gallery})
        self.assertEqual(
            (len(cases), len(keys), len(targets), len(photos)), (30, 30, 157, 14)
        )
        self.assertEqual([int((names == c).sum()) for c in ink.ABC], [10, 6, 3])

    def test_against_exhaustion(self):
        rng = np.random.default_rng(51)
        for k, n in [(2, 4), (2, 5), (3, 7)]:
            x = rng.integers(0, 10, (6, n, 3))
            out = s.decode(k, x)
            seq = list(product(range(3), repeat=n))
            for m in ["ink", "distinct", "closed", "fixed"]:

                def permitted(t, method=m, count=k):
                    if method == "ink":
                        return True
                    if len(set(t[:count])) != count:
                        return False
                    if method == "distinct":
                        return True
                    if method == "fixed" and t[:count] != tuple(range(count)):
                        return False
                    return set(t[:count]) == set(t[count:])

                possible = list(filter(permitted, seq))
                for row, actual in zip(x, out[m], strict=True):
                    chosen = max(
                        possible,
                        key=lambda t, row=row: sum(row[i, j] for i, j in enumerate(t)),
                    )
                    self.assertEqual(tuple(actual), chosen)

    def test_use_argument_evidence(self):
        x = np.eye(3)[[0, 0, 2, 1]].astype(float)
        x[1] *= 0.2
        o = s.decode(2, x[None, :, :])
        self.assertEqual(s.string(o["ink"][0]), "xxzy")
        self.assertEqual(s.string(o["closed"][0]), "xyxy")
        self.assertEqual(
            s.string(s.decode(2, np.zeros((1, 4, 3)))["closed"][0]), "xyxy"
        )

    def test_invalid(self):
        for x in [np.zeros((1, 3, 3)), np.full((1, 4, 3), np.nan), np.zeros((1, 4, 4))]:
            with self.assertRaises(ValueError):
                s.decode(2, x)

    def test_photos(self):
        cases, keys = material()
        x = ink.scores(cases)
        rows = s.evaluate(cases, keys, x)
        result = s.summary(rows)
        np.testing.assert_array_equal(
            result["ink"][:, [0, 3]], [[133, 17], [135, 18], [129, 16]]
        )
        np.testing.assert_array_equal(
            result["closed"], [[140, 11, 4, 23], [142, 10, 3, 24], [140, 14, 3, 23]]
        )
        self.assertEqual(result["fixed"][0, 3], 23)
        unusual = [r for r in rows if not r[1]["cycle"][0].all()]
        self.assertEqual(len(unusual), 11)
        summary = s.summary(unusual)
        self.assertEqual([summary[m][0, 3] for m in ["ink", "closed"]], [6, 6])


if __name__ == "__main__":
    unittest.main()
