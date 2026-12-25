import unittest

import numpy as np

from evaluate_rows import along, auc
from verifier import Verifier, encode, region, unit, verify


class Letters(unittest.TestCase):
    def test_histogram(self):
        x, index = encode(["aaa", "aba", "a"])
        np.testing.assert_allclose(np.linalg.norm(x.toarray(), axis=1), 1)
        self.assertIn((0, 0, "^a"), index)
        self.assertIn((0, 0, "a$"), index)
        self.assertIn((4, 2, "b"), index)
        n = len(index)
        b, _ = encode(["abc", "xx"], index)
        self.assertGreater(np.linalg.norm(b.toarray()[0]), 0)
        self.assertLess(np.linalg.norm(b.toarray()[0]), 1)
        self.assertEqual(b.toarray()[1].sum(), 0)
        self.assertEqual(len(index), n)

    def test_kernel(self):
        x = np.array([[1.0, 2.0, 3.0], [1, 1, 1], [0, 2, 1], [0, 1, 0]])
        y = ["ab", "a", "a", "bc"]
        v = Verifier(x, y)
        q = x[:2]
        cos, z = v.predict(q)
        xx = unit(x)
        primal = np.einsum("ij,ik->ijk", xx, xx).reshape(len(x), -1)
        target = v.target.toarray()
        weights = np.linalg.solve(
            primal.T @ primal + 0.1 * np.eye(primal.shape[1]), primal.T @ target
        )
        np.testing.assert_allclose(z, unit(primal[:2] @ weights), atol=1e-10)
        out = verify(v, (cos, z), [0, 1], ["ab", "abc"])
        self.assertAlmostEqual(out[0]["exact"], 1.0)
        self.assertEqual(out[1]["frequency"], 0)
        self.assertEqual(out[1]["exact"], 0)
        self.assertGreater(out[1]["letter"], 0)

    def test_location(self):
        np.testing.assert_allclose(region(np.eye(4)[::-1]), [0, 0, 0, 0])
        np.testing.assert_allclose(region(np.ones((10, 1))), np.ones(10))
        self.assertEqual(region(np.arange(6).reshape(1, -1))[0], 3)

    def test_alignment(self):
        self.assertEqual(along("aab", "abb"), [0, None, 2])
        self.assertEqual(along("ab", "aab"), [None, 0, 1])
        self.assertEqual(along("ab", "ab"), [0, 1])
        self.assertEqual(along("abc", ""), [])
        self.assertEqual(along("", "abc"), [None] * 3)

    def test_auc(self):
        self.assertEqual(auc([0, 1, 1], [1, 1, 2]), 0.75)
        self.assertIsNone(auc([1], [0]))
