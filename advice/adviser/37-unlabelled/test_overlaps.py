import unittest

from overlaps import MODES, counts, evaluate, overlap


class Overlap(unittest.TestCase):
    def test_exact(self):
        rows = [(i, 0) for i in range(6)]
        words = {
            rows[i]: line.split()
            for i, line in enumerate(
                [
                    "in den kasten",
                    "in den kasten",
                    "in den kästen",
                    "den kasten finden",
                    "",
                ]
            )
        }
        f = overlap(rows, words)
        self.assertEqual(f(rows[0], rows[1]), (True, True))
        self.assertEqual(f(rows[1], rows[2]), (False, False))
        self.assertEqual(f(rows[0], rows[3]), (True, False))
        self.assertEqual(f(rows[0], rows[4]), (False, False))
        self.assertIsNone(f(rows[0], rows[5]))
        self.assertEqual(
            counts([f(rows[0], b) for b in rows[1:]]),
            {"n": 5, "readings": 4, "pairs": 2, "triples": 1},
        )

    def test_no_reuse(self):
        rows = [(i, 0) for i in range(3)]
        data = {
            tag: {"top": [[0, 0, 0, 1, 0, 0, 0.92], [1, 0, 1, 2, 0, 0, 0.91]]}
            for tag in MODES
        }
        with self.assertRaises(ValueError):
            evaluate(rows, {}, data)
