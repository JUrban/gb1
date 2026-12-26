"""Small exhaustive placement oracles and publication examples with invented text."""

import unittest
from itertools import combinations, product
from unittest.mock import patch

from places56 import MARK, compare, fixed, split, tally
from probe56 import add_bar, core_formula, passage, project
from published56 import (
    FIX,
    alternatives,
    c,
    g,
    machine,
    parse_edits,
    publisher,
    recover,
    shifts,
    surface,
    visible,
)


def enumerate_fixed(a, b):
    for n in range(min(len(a), len(b)), -1, -1):
        edges = []
        for i in combinations(range(len(a)), n):
            for j in combinations(range(len(b)), n):
                path = set(zip(i, j, strict=True))
                if all(a[x] == b[y] != MARK for x, y in path):
                    edges.append(path)
        if edges:
            return tuple(sorted(set.intersection(*edges)))


M = ("m",)
W = ("w", "sehen")
V = ("w", "lesen")


def enumerate_places(a, b):
    """Enumerate every admissible path. Save exact pairs and insertion gaps."""

    def paths(i, j, cost, assigned):
        if (i, j) == (len(a), len(b)):
            yield cost, assigned
            return
        gap = sum(z != M for z in a[:i])
        if i < len(a):
            yield from paths(i + 1, j, cost + (1.5 if a[i] == M else 1), assigned)
        if j < len(b):
            new = assigned | {j: (gap, None)} if b[j] == M else assigned
            yield from paths(i, j + 1, cost + (1.5 if b[j] == M else 1), new)
        if i < len(a) and j < len(b) and a[i][0] == b[j][0]:
            new = assigned | {j: (gap, i)} if b[j] == M else assigned
            yield from paths(i + 1, j + 1, cost + (a[i] != b[j]), new)

    all_paths = list(paths(0, 0, 0, {}))
    low = min(score for score, _ in all_paths)
    return {
        j: {p[j] for score, p in all_paths if score == low}
        for j, x in enumerate(b)
        if x == M
    }


def seqs(alphabet):
    return [x for size in range(4) for x in product(alphabet, repeat=size)]


class Placements(unittest.TestCase):
    def test_unique_anchors(self):
        for a, b in product(seqs(("aa", "bb", MARK)), repeat=2):
            self.assertEqual(fixed(a, b), enumerate_fixed(a, b))

    def test_all_destinations(self):
        for a, b in product(seqs((M, W, V)), repeat=2):
            self.assertEqual(alternatives(a, b), enumerate_places(a, b))

    def test_transfer(self):
        a, b, edges = compare(split("„¤“ sollte sein"), split("sollte ¤ sein"))
        self.assertEqual(len(edges), 2)
        self.assertEqual(tally(a, b)["loss"], 1)
        self.assertEqual(tally((1, 1), (0, 1))["ordinal_crossings"], 1)
        self.assertEqual(tally((1, 1), (0, 1))["loss"], 0)

    def test_same_formula_second_slot(self):
        self.assertEqual(alternatives([M, W, M], [M]), {0: {(0, 0), (1, 2)}})
        self.assertEqual(alternatives([M, W, M], [M, M]), {0: {(0, 0)}, 1: {(1, 2)}})

    def test_order(self):
        self.assertEqual(
            shifts(c.new_toks("$a$ ist $b$", 0, 95), "ist $a$ $b$", 2), [1]
        )
        self.assertEqual(
            shifts(c.new_toks("ist $a$ nun", 0, 95), "¤ ist $a$ nun", 2), []
        )

    def test_cutoff(self):
        edits = list(
            parse_edits(
                "r04\tinsert\t1\t$A$\t59\nr04\tinsert\t1\t$B$\t60\nr05\tinsert\t1\t$C$\t60",
                4,
            )
        )
        self.assertEqual([e["text"] for e in edits], ["$B$"])

    def test_skip_mixed_words(self):
        self.assertEqual(core_formula("¤. "), "¤")
        for t in ["¤wort", "¤¤", "text$A$", "$A$$B$"]:
            self.assertEqual(core_formula(t), t)
        self.assertEqual(visible("~~¤~~ $x$ und ¤.").count(MARK), 1)


class Publication(unittest.TestCase):
    def setUp(self):
        cache = patch.dict(machine._CACHE, {"tc": {}})
        cache.start()
        self.addCleanup(cache.stop)

    def test_period(self):
        words = surface("also ¤.")
        toks = c.new_toks("also $X$", 0, 90)
        printed, stats, _, _ = g.merge_row(words, toks)
        self.assertEqual(printed, "also $X$ ¤.")
        self.assertEqual(stats["marks left"], 0)
        projected, stats = project(words, toks)
        self.assertEqual(projected, "also $X$")
        self.assertEqual(stats["formulas at a mark of the edition"], 1)

    def test_quoted(self):
        words = surface("„¤“ bleibt")
        toks = c.new_toks("„$z$“ bleibt", 0, 90)
        text, _, _, _ = g.merge_row(words, toks)
        self.assertNotIn("$z$", text)
        self.assertEqual(project(words, toks)[0], "$z$ bleibt")

    def test_struck(self):
        orig = [{"row": 2, "k": 1, "text": "¤", "struck": False}]

        def try_op(op):
            edits = [
                {"op": op, "row": 2, "where": "1", "text": "~~$x$~~ $y$", "cert": 80}
            ]
            out, skipped = c.apply(orig, edits, rows={2})
            self.assertFalse(skipped)
            return [(t["text"], t["struck"]) for t in out]

        self.assertIn(("$", False), try_op("formula"))
        self.assertEqual(try_op("replace"), [("$x$", True), ("$y$", False)])

    def test_translation(self):
        row = {
            "kind": "U",
            "at_marks": ["$x$"],
            "words_changed": False,
            "text": "$x$ noch?",
        }
        self.assertEqual(machine.second_pass_english(row, "still? ¤"), "still? $x$")
        self.assertIsNone(
            machine.second_pass_english(dict(row, words_changed=True), "still? ¤")
        )

    def test_fixed_punctuation(self):
        pub = publisher(FIX)
        for words, edit, expected in [
            ("also ¤.", "also $X$", "also $X$."),
            ("„¤“ bleibt", "„$z$“ bleibt", "„$z$“ bleibt"),
        ]:
            toks = c.new_toks(edit, 0, 90)
            repaired, _ = pub.repair_formula_lines(
                toks, [{"row": 0, "text": edit, "cert": 90}]
            )
            self.assertEqual(pub.merge_row(surface(words), repaired)[0], expected)

    def test_unresolved_sites(self):
        result = next(item for k, _, item in recover(FIX) if k == (49, 19))
        positions = add_bar(*result, rev=FIX)
        self.assertEqual(positions["before"]["$M$"], [4, 6])
        self.assertEqual(
            positions["added"], {"$M$": [4], r"$\overline{M}$": [6], "$e i o$": [12]}
        )
        self.assertEqual(passage(FIX)["balance"], [1, 0, 1])
