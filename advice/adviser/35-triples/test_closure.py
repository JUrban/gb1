import unittest

from closure import interval, size_example, step, triples


class Checks(unittest.TestCase):
    def test_order(self):
        for k in range(1, 7):
            a = triples(k)
            self.assertEqual(len(set(a)), k**3)
            self.assertEqual(a[: (k - 1) ** 3], triples(k - 1))
            self.assertEqual(interval(k - 1, k)[0], (1, 1, k))
            self.assertEqual(interval(k - 1, k)[-1], (k, k, k))

    def test_initial(self):
        k, seen = step(0, 1, lambda q: ("x", "y"))
        self.assertEqual((k, seen), (3, [((1, 1, 1), 2, 3)]))
        k, seen = step(0, 1, lambda q: ("x", "x"))
        self.assertEqual((k, seen), (2, [((1, 1, 1), 2, 2)]))
        self.assertEqual(step(0, 1, lambda q: (1, 1))[0], 1)

    def test_next(self):
        self.assertEqual(step(1, 3, lambda q: (q[0], q[2]))[0], 3)
        self.assertEqual(step(1, 3, lambda q: (q, q))[0], 29)
        self.assertEqual(step(1, 3, lambda q: ((q, 0), (q, 1)))[0], 55)
        self.assertEqual(len(interval(1, 3)), 26)

    def test_reading(self):
        for k in range(2, 8):
            out = size_example(k)
            self.assertEqual(out["satisfying"], 2**k - 2)
            self.assertFalse(out["valid"])
