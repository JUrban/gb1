from itertools import product
import unittest

from editor_control import control, distribution


class Control(unittest.TestCase):
    def test_exact_rotation(self):
        for n in range(1, 8):
            windows = [(i, j) for i in range(n) for j in range(i+1, n+1)]
            for bits in product(range(2), repeat=n):
                bad = [i for i in range(n) if bits[i]]
                scores = distribution(n, bad, windows)
                for k, score in enumerate(scores):
                    shifted = bits[k:] + bits[:k]
                    self.assertEqual(score, sum(any(shifted[i:j]) for i, j in windows))

    def test_multiple_pages_and_coincident_flags(self):
        sample = dict(n=4, bad=[0], windows=[[0, 1], [0, 1]])
        stats = control([sample, sample])
        self.assertEqual(stats["hits"], 4)
        self.assertEqual(stats["expected_hits"], 1.)
        self.assertEqual(stats["fraction_at_least_observed"], 1/16)
        with self.assertRaises(ValueError):
            distribution(4, [1, 1], [])


class Local(unittest.TestCase):
    def test_alignment_and_recall(self):
        from editor_score import alignment, performance
        words = ["a", "x", "c"]
        bad, missing = alignment(["a", "b", "c", "d"], words)
        self.assertEqual((bad, missing), ({1: "b"}, 1))
        self.assertEqual(alignment(["a", "c"], words), ({1: None}, 0))
        data = {(1, 0): (words, bad), (2, 0): (words, bad)}
        marks = {(1, 0): {0: [], 2: []}}
        self.assertEqual(performance(data, marks, 0)["hits"], 0)
        self.assertEqual(performance(data, marks, 1)["hits"], 2)
        self.assertEqual(performance(data, marks, 1)["recall"], 0.5)


class Coverage(unittest.TestCase):
    def test_grouped_and_shared_events(self):
        from editor_control import with_coverage
        p = dict(n=5, windows=[[0, 2], [1, 3]], bad=[1, 3, 4], events=[[1, 3], [1], [4]])
        q = dict(n=5, windows=[], bad=[0])
        outcome = with_coverage([p, q])
        self.assertEqual(outcome["hits"], 2)
        stats = outcome["coverage"]
        self.assertEqual(stats["covered_positions"], 1)
        self.assertEqual(stats["covered_events"], 2)
        self.assertEqual(stats["recall"], 0.5)
        self.assertAlmostEqual(stats["expected_events"], 2.2)
        with self.assertRaises(ValueError):
            with_coverage([dict(p, events=[[1, 3]])])

    def test_coverage_by_slicing(self):
        from editor_control import with_coverage
        for n in range(1, 7):
            for mask in product(range(2), repeat=n):
                event = [i for i in range(n) if mask[i]]
                if not event:
                    continue
                page = dict(n=n, windows=[[0, 1], [n-1, n]], bad=event, events=[event])
                c = with_coverage([page])["coverage"]
                expected = sum(bool(mask[k] or mask[k-1]) for k in range(n))/n
                self.assertAlmostEqual(c["expected_events"], expected)
