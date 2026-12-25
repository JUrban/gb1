"""Enumerate optimal alignments and test the registered substitution boundaries."""
from functools import lru_cache
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from shared_words import unique_pairs, stable, merged, propose, evaluate


def brute(a, b):
    @lru_cache(None)
    def walk(i, j):
        if i == len(a) and j == len(b):
            return 0, [()]
        choices = []
        if i < len(a):
            k, paths = walk(i+1, j)
            choices.append((k+1, [(None,)+s for s in paths]))
        if j < len(b):
            k, paths = walk(i, j+1)
            choices.append((k+1, paths))
        if i < len(a) and j < len(b):
            k, paths = walk(i+1, j+1)
            choices.append((k+(a[i] != b[j]), [(j,)+s for s in paths]))
        best = min(k for k, _ in choices)
        return best, [s for k, paths in choices if k == best for s in paths]
    _, paths = walk(0, 0)
    return {i: partners[0] for i, partners in enumerate(zip(*paths))
            if len(set(partners)) == 1 and partners[0] is not None}


class Shared(unittest.TestCase):
    def test_all_short_sequences(self):
        strings = [s for i in range(6) for s in product("ab", repeat=i)]
        for a, b in product(strings, repeat=2):
            self.assertEqual(unique_pairs(a, b), brute(a, b), (a, b))

    def test_edge(self):
        self.assertEqual(stable(["a"], ["b"]), {0: 0})
        self.assertFalse(stable(["a"], ["a", "b"]))
        self.assertFalse(stable(["a", "a"], ["a"]))
        self.assertEqual(propose("alt", "alt", "neu", "neu")["shared"], "neu")

    def test_independent_changes(self):
        a = "es ist gut hier und dort"
        strict = "es ist gut hier und da"
        f, r = "es war gut hier und dort", "es war gut hier und fort"
        result = propose(a, strict, f, r)
        self.assertEqual(result["shared"], "es war gut hier und da")
        self.assertEqual(result["whole"], strict)
        self.assertEqual(propose(a, a, f, r)["whole"], a)
        self.assertEqual(propose(a, a, f, f)["whole"], f)
        self.assertEqual(propose(a, a, f, a)["shared"], a)

    def test_accents_punctuation_formula_and_adjacency(self):
        for x, y, z in (("für", "Über", "Über"), ("für?", "Über", "für?"), ("a", "¤", "a"),
                        ("42", "neu", "42"), ("a b", "c d", "a b")):
            self.assertEqual(propose(x, x, y, y)["shared"], z)

    def test_invalid_input_and_absent_seal(self):
        with self.assertRaises(ValueError):
            merged({(1, 0): dict(target=True)}, {})
        with TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                evaluate(*([Path(tmp)]*6))


if __name__ == "__main__":
    unittest.main()
