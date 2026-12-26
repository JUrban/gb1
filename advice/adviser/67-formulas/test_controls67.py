"""Behavioral checks on invented formulas and a full public replay."""

import json
import unittest
from fractions import Fraction
from itertools import permutations
from pathlib import Path

from compare67 import analyze, credit, galleries, h41, h44, parts, rank, similarity
from controls67 import Item, copy_sets, read, signs
from exchange67 import exchange
from roles67 import check, look_ahead, same_row, unlift

HERE = Path(__file__).resolve().parent


def tree(tex):
    out = analyze(tex)[0]
    assert out
    return out


class TestControls(unittest.TestCase):
    def test_copy_address(self):
        word = r"$X \seq Y$"
        x = Item("u", 1, "r02.1", word)
        y = Item("u", 1, "r03.1", word)
        z = Item("v", 2, "r04.1", word)
        paired = {
            x.address: word,
            y.address: word,
            z.address: word,
            (1, 4, 1): r"$X \to Y$",
            (1, 5, 1): r"$A \lor (X \seq Y)$",
        }
        strict, relaxed = copy_sets(paired, [x, y, z])[x.address]
        self.assertEqual(strict, {z.address})
        self.assertEqual(relaxed, {z.address, (1, 4, 1)})
        self.assertNotEqual(signs(r"X \to Y"), signs(r"X \seq Y"))

    def test_omit(self):
        book = {
            (1, 2, 1): r"$A \to (B \to A)$",
            (1, 3, 1): r"$A \to B$",
            (2, 1, 2): r"$A \to B$",
        }
        found = galleries(book, {"u": [1], "v": [2]}, {(1, 2, 1), (2, 1, 2)})
        self.assertEqual(found, {"u": {tree(r"A \to B")}, "v": set()})

    def test_multiset(self):
        atom = tree(r"A \to B")
        big = tree(r"(A \to B) \lor (A \to B)")
        other = tree(r"B \to A")
        self.assertEqual(parts(big)[atom], 2)
        self.assertEqual(similarity(atom, big), (False, Fraction(1, 2)))
        self.assertEqual(rank({big, atom}, {atom}), {atom})
        for gallery in [set(), {other}]:
            self.assertEqual(credit(rank({big, atom}, gallery), atom), Fraction(1, 2))

    def test_swapped_roles(self):
        a, b = tree(r"A \to X"), tree(r"B \to X")
        later = [tree(r"(X \to Z) \to (B \to Z)"), tree(r"(X \to Z) \to (A \to Z)")]
        self.assertEqual(look_ahead({a, b}, b, later), {a})
        self.assertEqual(look_ahead({a, b}, a, later), {b})
        self.assertIsNone(unlift(tree(r"(X \to Y) \to (A \to Z)")))

    def test_instance(self):
        opts = {tree(r"A \lor (A \to B)"), tree(r"A \lor (A \to A)")}
        self.assertEqual(
            same_row(opts, r"$u \lor (u \to f)=u$"), {tree(r"A \lor (A \to B)")}
        )

    def test_exchange(self):
        m = [[Fraction(1, 2), 1, 0], [0, 1, 0], [1, Fraction(1, 3), 1]]
        totals = [
            sum(m[i][j] for i, j in enumerate(order))
            for order in permutations(range(3))
        ]
        out = exchange(m)
        self.assertEqual(out["assignments"], len(totals))
        self.assertEqual(out["at_least_observed"], sum(v >= totals[0] for v in totals))

    def test_replay(self):
        text, layer, p, h = read()
        got = {"H41": h41(text, layer, p), "H44": h44(text, h)}
        self.assertEqual(got, json.loads((HERE / "counts.json").read_text()))
        self.assertEqual(got["H41"]["by"]["all"]["restored"], 26)
        all44 = got["H44"]["by"]["all"]
        self.assertEqual((all44["strict_ledger"], all44["strict_plain"]), (29, 30))
        self.assertEqual(check(), json.loads((HERE / "roles.json").read_text()))
