import unittest

import numpy as np

from retrieval import neighborhood, percentile, pool
from verifier import region


class Retrieval(unittest.TestCase):
    def test_pool(self):
        rng = np.random.default_rng(42)
        sizes = [6, 1, 3, 4, 6]
        for m in range(1, 10):
            data = rng.random((m, sum(sizes)))
            position = (np.arange(m) + 0.5) / m
            got = pool(data, sizes, position)
            for i, view in enumerate(np.split(data, np.cumsum(sizes)[:-1], axis=1)):
                np.testing.assert_array_equal(got[:, i], region(view))
            square = rng.random((m, m))
            np.testing.assert_array_equal(
                pool(square, [m], position, True)[:, 0], np.diag(square)
            )
        with self.assertRaises(ValueError):
            pool(np.eye(3), [0, 3], np.arange(3))

    def test_rank(self):
        s = np.array([[0, 1, 2, 3], [2, 2, 2, 1], [9, 9, 9, 9]])
        c = np.array([3, 1, 0])
        np.testing.assert_array_equal(percentile(s, c), [0.875, 0.625, 0.5])
        near = neighborhood([5, 1, 5, 2], 2)
        np.testing.assert_array_equal(near, [[0, 2], [1, 3], [2, 0], [3, 1]])
        np.testing.assert_array_equal(percentile(s, c, near), [0.75, 0.75, 0.50])
        with self.assertRaises(ValueError):
            neighborhood([1])
