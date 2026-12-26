import json
import unittest
from itertools import product
from pathlib import Path

from foils61 import candidates, ceiling
from hertz61 import QUERY, pick, selection
from ink61 import EXCLUDE, examples
from joint61 import lexical, proposed
from panel61 import HERE, Card, Pair, archive, lines, masked, panel, private
from score61 import common, distance, score_one


class ControlledTest(unittest.TestCase):
    def test_threshold_counts_different_pages(self):
        r = {
            (fold, page, j): {"a1": ("xx",), "chain": ("yy",)}
            for fold, page in ((0, 1), (1, 3), (2, 7))
            for j in range(2)
        }
        q = [Pair(k, 0, 0) for k in r]
        self.assertEqual(candidates(r, q, 0, 2), {"yy": ["xx"], "xx": ["yy"]})
        self.assertEqual(candidates(r, q[:4], 0, 2), {})
        self.assertEqual(candidates(r, q, 1, 3), {})
        self.assertEqual(candidates(r, q, 1, 1, True), {})

    def test_exhaustive_ceiling(self):
        alphabet = ("x", "y", "z")
        for a in product(alphabet, repeat=3):
            for b in product(alphabet, repeat=2):
                opts = {j: ("x", "y") for j in range(len(b))}
                gold = min(distance(a, c) for c in product(*[(w, "x", "y") for w in b]))
                self.assertEqual(ceiling(a, b, opts), gold)

    def test_ambiguous(self):
        self.assertIsNone(common(("xx", "xx"), ("xx",), ("xx",), 0, 0))
        self.assertIsNone(common(("xx",), ("yy",), ("¤",), 0, 0))
        self.assertEqual(common(("xx",), ("zz",), ("yy",), 0, 0), "yy")

    def test_harm_and_abstention(self):
        k = (0, 1, 2)
        card = Card(("aa", "bb"), Pair(k, 0, 0), False)
        rows = {k: {"chain": ("aa",), "a1": ("aa",)}}
        choices = {"row": "bb", "page": None, "ink": "aa"}
        d = score_one(card, rows, {k: ("aa",)}, choices)
        self.assertEqual((d["row_harm"], d["page_open"], d["ink_gained"]), (1, 1, 1))
        self.assertEqual(d["page_changed"], 0)
        self.assertEqual(d["possible_gain"], 0)

    def test_joint(self):
        s = {0: (("haben", "hat"), "haben"), 2: (("werden", "wird"), None)}
        src = ["hat", "¤", "wird"]
        self.assertEqual(proposed(src.copy(), s, "reader"), ["haben", "¤", "wird"])
        self.assertEqual(
            lexical(proposed(src.copy(), s, "plural")), ("haben", "werden")
        )
        self.assertEqual(proposed(src.copy(), s, "singular"), src)

    def test_no_marker_on_other_page(self):
        r = {
            (0, 1, 1): {"chain": ("xx", "yy")},
            (0, 1, 3): {"chain": ("z", "aa")},
            (0, 2, 1): {"chain": ("outside",)},
        }
        cards = [
            Card(("xx", "a"), Pair((0, 1, 1), 0, 0), True),
            Card(("aa", "b"), Pair((0, 1, 3), 1, 1), False),
        ]
        s = list(lines(r, cards, True))
        self.assertEqual(s, ["", "01 xx/a  ___ yy", "... [1]", "02 aa/b  z ___"])
        with self.assertRaises(ValueError):
            masked(r, cards + cards)
        with self.assertRaises(ValueError):
            private(Path(__file__))

    def test_pick(self):
        boxes = {1: (1, 2, 4, 10), 2: (1, 1, 6, 10), 3: (0, 0, 12, 20)}
        self.assertEqual(pick(boxes, [1, 2, 3], 3, 6), 2)
        self.assertIsNone(pick(boxes, [1, 2, 3], 0, 3))

    def test_pages_and_cohort(self):
        rows, refs = archive()
        self.assertFalse(refs)
        cards = panel(rows)
        self.assertEqual((len(cards), sum(c.disputed for c in cards)), (60, 31))
        self.assertEqual(len({c.site.row for c in cards}), 60)
        target = {c.site.row[1] for c in cards}
        gallery = {p for p, *_ in examples({w for c in cards for w in c.pair})}
        self.assertFalse(target & gallery)
        self.assertFalse((set(selection()) | target | gallery) & EXCLUDE)
        self.assertEqual([(4, r, k) for r, k, *_ in selection()[4]], [QUERY])
        for name in ("row", "page", "ink"):
            answers = json.loads((HERE / (name + ".json")).read_text())
            self.assertEqual(len(answers), len(cards))
            for y, c in zip(answers, cards, strict=True):
                self.assertTrue(y is None or y in c.pair)
