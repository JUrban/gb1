import unittest

import numpy as np

from bench import summarize
from menus import fit, groups, menus, rotate, row_scores, support


class MenuTest(unittest.TestCase):
    def setUp(self):
        names = [
            "frage",
            "mengen",
            "mengen",
            "menge",
            "gefüllt",
            "aufgabe",
            "sätze",
            "wärme",
        ]
        self.bank = fit(np.array(names), np.eye(len(names), dtype=np.float32))

    def test_derange(self):
        addresses = [(3, 3), (4, 1), (3, 2), (4, 2)]
        self.assertEqual(rotate(addresses, [2, 3, 2, 1]), {3: 2, 2: 0, 0: 1, 1: 3})
        self.assertEqual(
            groups(addresses, [(4, 1, 1), (3, 3, 1), (4, 1, 2)]), [[1], [0, 2], [], []]
        )
        with self.assertRaises(ValueError):
            rotate([(1, 2)], [1])

    def test_maximum_and_empty(self):
        b = self.bank
        scores = row_scores([[1, 0], [1], [0], []], b["X"], b)
        np.testing.assert_allclose(scores[0], np.maximum(scores[1], scores[2]))
        m = dict(menus({"mengen", "frage"}, b, {"auto": scores[0], "empty": scores[3]}))
        for mode, words in m.items():
            self.assertEqual(len(words), 0 if mode.startswith("empty") else 5)
            self.assertFalse(set(words) & {"mengen", "frage"})
        self.assertEqual(m["text"][0], "menge")
        # Multiple nonsense forms from the same donor can tie. The lexical tie-break is global.
        self.assertEqual(m["auto_plus"][0], "meng")

    def test_text_bonus(self):
        b = self.bank
        words = list(b["vocab"]) + list(b["novel"])
        scores = np.zeros(len(words))
        scores[words.index("wärme")] = 0.5
        scores[words.index("fragen")] = 0.45
        m = dict(menus({"frage"}, b, {"auto": scores}))
        self.assertEqual(m["auto_merged"][0], "wärme")
        self.assertEqual(m["auto_plus"][0], "fragen")
        self.assertNotIn("fragen", m["auto_known"])

    def test_votes(self):
        self.assertEqual(support(["frage", "frage", "frages"])["fragen"], 2)
        b = self.bank
        empty = dict(menus(set(), b, {}))
        self.assertEqual(empty["text"][0], "mengen")

    def test_repeat(self):
        item = {
            "missing": ["frage", "frage", "mengen"],
            "known": ["frage", "frage"],
            "novel": ["mengen"],
            "automatic": 1,
            "labelled": 0,
            "n": 4,
            "choices": {"guess": ["frage"]},
        }
        result = summarize([item])["metrics"]["guess"]
        self.assertEqual((result["pairs"], result["hits"], result["rows"]), (1, 2, 1))
