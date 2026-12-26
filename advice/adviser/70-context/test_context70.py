"""Synthetic masks, selection and scoring invariants, plus the worker's public weak-entry counts."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from panel70 import HERE, ROOT, Card, Versions, choose, make, masked, prompts
from parallel70 import descriptor
from score70 import distance, parse, randomization, report
from transfer70 import labels
from underline70 import extent

# isort: split
from panel68 import Row
from scholar_loop import weak_entry


class Context(unittest.TestCase):
    def test_neighbors(self):
        words = ("heute", "hat", "sie", "formeln")
        r = Row(0, 2, 3, words, words, words, None)
        old = Versions(("eine",), ("der",), True)
        lines = {(0, 2, 4): old}
        self.assertEqual(choose(r, lines), (3, 1))
        lines[0, 2, 2] = old
        self.assertEqual(choose(r, lines), (0, -1))
        self.assertIsNone(choose(r, {(0, 3, 2): old}))
        self.assertIsNone(choose(r, {(0, 2, 1): old}))

    def test_tie_and_nonwords(self):
        r = Row(0, 2, 3, (), ("der",), ("der", "der"), None)
        self.assertIsNone(choose(r, {(0, 2, 2): Versions(("was",), ("war",), True)}))
        old = Versions(("er", "¤"), ("er", "1"), True)
        r = Row(0, 2, 3, (), ("dieser",), ("dieser",), None)
        self.assertIsNone(choose(r, {(0, 2, 2): old}))

    def test_masking(self):
        a, b = (0, 2, 1), (0, 2, 2)
        lines = {
            a: Versions(("aus", "der"), ("vor", "der"), True),
            b: Versions(("auch", "heute"), ("heute",), True),
        }
        cards = [Card(a, 1, 1, True), Card(b, 0, -1, False)]
        remasked = masked(lines, cards)
        self.assertEqual(remasked[b].text, ("auch", "he_"))
        self.assertEqual(remasked[b].final, ("he_",))
        self.assertEqual(
            list(prompts(cards, lines, True)),
            [
                "1 AFTER vor de_ | A he_ | B auch he_",
                "2 BEFORE he_ | A aus de_ | B vor de_",
            ],
        )

    def test_input(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "dummy.txt"
            for invalid in ("1 wenn", "2 der", "1 de", "1 der gestern", "1 der!!", ""):
                p.write_text(invalid)
                with self.assertRaises(ValueError):
                    parse(p, 1, ["de"])
            p.write_text("1 der!")
            self.assertEqual(parse(p, 1, ["de"]), [[("der", True)]])

    def test_score(self):
        self.assertEqual(distance(("und", "es"), ("es",)), 1)
        self.assertEqual(distance(("es", "ist"), ("und", "es", "war")), 2)
        self.assertEqual(randomization([1, 1]), "1/2")
        self.assertEqual(randomization([2, 0, -2]), "1")
        self.assertEqual(randomization([0, 0]), "1")

    def test_replay(self):
        self.assertEqual(report(), json.loads((HERE / "results.json").read_text()))
        cards, lines = make()
        self.assertEqual(sum(lines[c.neighbor].scored for c in cards), 74)
        self.assertFalse(any(c.key[1] == 87 for c in cards))

    def test_worker(self):
        # All ordinary 1929/30 proof folders in the two rounds. No private proof code.
        out = {}
        for p in ["t10", "t13", "t18", "t21"]:
            out[p] = []
            for d in [
                "referee_second_brief",
                "mendref_sonnet",
                "mendref_round2_sonnet",
            ]:
                if p == "t21" and d == "mendref_round2_sonnet":
                    continue
                t = (
                    (ROOT / "annotations/scholar_loop/ms2930" / d / p / "referee.tsv")
                    .read_text()
                    .splitlines()
                )
                [v] = t
                by_hand = int(v.split("\t")[4])
                self.assertEqual(weak_entry(t), by_hand)
                out[p].append(by_hand)
        self.assertEqual(
            out, {"t10": [0, 0, 1], "t13": [0, 1, 1], "t18": [1, 18, 15], "t21": [3, 0]}
        )


class Geometry(unittest.TestCase):
    def test_stroke(self):
        ink = np.zeros((40, 200), dtype=bool)
        ink[:, 10:13] = True
        ink[33:35, :] = True
        self.assertEqual(extent(ink, False).shape, (40, 3))
        self.assertEqual(extent(ink, True).sum(), 96)
        self.assertAlmostEqual(np.linalg.norm(descriptor(ink, True)), 1.0)
        self.assertEqual(ink.sum(), 514)

    def test_no_reduction(self):
        for shape in [(6, 8), (6, 34)]:
            a = np.ones(shape, dtype=bool)
            self.assertIs(extent(a, True), a)
        thin = np.zeros((30, 150), dtype=bool)
        thin[9, :] = True
        self.assertIs(extent(thin, False), thin)

    def test_labels(self):
        info = labels(
            "- **l04!** _Name_\n- **l05** $a_b_c$\n  <sub>note: long underline</sub>"
        )
        self.assertEqual(
            info,
            {
                4: {"emphasis": True, "note": False},
                5: {"emphasis": False, "note": True},
            },
        )


if __name__ == "__main__":
    unittest.main()
