import unittest
from itertools import product
from unittest.mock import patch

from aligned42 import assess, replay, worker


def all_paths(r, h):
    # Literal enumeration to check the DP. Fields are edits, matches, extras, missing.
    if not r or not h:
        yield len(r) + len(h), 0, len(h), len(r)
        return
    for e, m, x, d in all_paths(r[1:], h[1:]):
        yield e + (r[0] != h[0]), m + (r[0] == h[0]), x, d
    for e, m, x, d in all_paths(r[1:], h):
        yield e + 1, m, x, d + 1
    for e, m, x, d in all_paths(r, h[1:]):
        yield e + 1, m, x + 1, d


class TestAlignments(unittest.TestCase):
    def test_tie_at_end(self):
        got = assess("abc", "abx")
        self.assertEqual(got["combined"], [0, 1, 1])
        self.assertEqual(got["fewest_gaps_in_chosen_window"], 1)
        self.assertEqual(assess("abc", "abx", False)["combined"], [0, 0, 0])

    def test_combined_maximum_is_not_sum(self):
        got = assess("abcd", "acbd")
        self.assertEqual(got["combined"], [0, 2, 2])
        self.assertEqual(got["extra"][2] + got["missing"][2], 3)
        self.assertEqual(got["fewest_gaps_in_chosen_window"], 0)

    def test_every_binary_sequence_to_length_three(self):
        vocab = [s for k in range(4) for s in product("ab", repeat=k)]
        for r, h in product(vocab, repeat=2):
            for infix in [True, False]:
                windows = (
                    [h[i:j] for i in range(len(h) + 1) for j in range(i, len(h) + 1)]
                    if infix
                    else [h]
                )
                paths = [p for window in windows for p in all_paths(r, window)]
                cost = min(p[0] for p in paths)
                best = [(m, x, d, x + d) for e, m, x, d in paths if e == cost]
                got = assess(r, h, infix)
                self.assertEqual(cost, got["errors"])
                fields = ["matched", "extra", "missing", "combined"]
                self.assertIn(tuple(got[k][1] for k in fields), best)
                for name, vals in zip(fields, zip(*best), strict=True):
                    self.assertEqual(got[name][::2], [min(vals), max(vals)])

    def test_mock_run(self):
        cases = [(n, "abcd", {"x": "acbd"}) for n in [12, 13, 14, 16, 20, 21]]
        with patch.object(worker, "load_blocks", return_value=cases):
            result = replay("x", "r")
        self.assertEqual(result["total"]["combined"], [0, 12, 12])
        self.assertFalse(result["strict_majority_for_all"])
        with patch.object(worker, "load_blocks", return_value=cases[:-1]):
            self.assertRaises(ValueError, replay, "x", "r")
