"""Small examples independent of all manuscripts and response archives."""

import unittest
from itertools import product

import numpy as np

from diagonal49 import classify, filtered, offset, score, select
from evaluate49 import assess, distance, options, ranking
from score_spots49 import comparison, hits
from search49 import keep, offer, rotate, units, vote


def brute(a, b):
    if not a or not b:
        return len(a) + len(b)
    return min(
        1 + brute(a[1:], b),
        1 + brute(a, b[1:]),
        int(a[0] != b[0]) + brute(a[1:], b[1:]),
    )


def candidate(word, component, strength):
    return {"component": component, "strength": strength, "word": word}


class TestAgreement(unittest.TestCase):
    def test_distance(self):
        strings = [list(s) for n in range(4) for s in product("ab", repeat=n)]
        for a, b in product(strings, repeat=2):
            self.assertEqual(distance(a, b), brute(a, b))

    def test_choices(self):
        self.assertEqual(options(["x", "y"], ["y"], "x"), (True, False))
        self.assertEqual(options(["x"], ["a"], "x"), (False, True))
        self.assertEqual(options(["x"], ["a"], "z"), (False, False))
        self.assertEqual(options(["x", "y"], ["b"], "x"), (True, True))
        self.assertEqual(options(["x"], [], "x"), (True, False))

    def test_cannot_vote_twice_per_page(self):
        ranks = [
            (i, 0, 0, s, c)
            for i, s, c in [
                (1, "der", 0.9),
                (1, "der", 0.89),
                (3, "neu", 0.8),
                (4, "neu", 0.7),
            ]
        ]
        v = vote(ranks)
        self.assertEqual(v["word"], "neu")
        self.assertEqual(v["strength"], 0.7)
        self.assertEqual(
            vote([(1, 0, 0, "abc", 0.9), (2, 0, 0, "abc", 0.8), (3, 0, 0, "abc", 0.7)])[
                "strength"
            ],
            0.8,
        )
        with self.assertRaises(ValueError):
            vote(ranks[:3])

    def test_abstain(self):
        for choices in [
            ("x", "x", "etwas"),
            ("abc", "abd", "abe"),
            ("ab3", "ab3", "ab3"),
        ]:
            self.assertIsNone(vote([(i, 0, 0, w, 0.8) for i, w in enumerate(choices)]))

    def test_offers(self):
        votes = [
            candidate("zum", 2, 0.9),
            candidate("für", 1, 0.9),
            candidate("jetzt", 3, 0.81),
        ]
        self.assertEqual(offer(votes, [], []), votes[1])
        self.assertEqual(offer(votes, ["für"], ["zum"]), votes[2])
        self.assertEqual(filtered(votes, ["nicht"], ["zum"]), votes[2])
        self.assertIsNone(offer(votes, ["jetzt", "für"], ["zum"]))

    def test_rotate(self):
        rows = {k: {"fold": i} for k, i in [(1, 0), (2, 1), (3, 0), (4, 1), (5, 0)]}
        self.assertEqual(
            rotate(rows, {1: 4, 2: 0, 3: 3, 4: 6, 5: 3}), {3: 5, 5: 1, 1: 3, 2: 4, 4: 2}
        )
        with self.assertRaises(ValueError):
            rotate({1: rows[1]}, {1: 2})

    def test_exclusion(self):
        self.assertFalse(keep((22, 20)))
        self.assertTrue(keep((22, 19)))
        self.assertFalse(keep((58, 1)))

    def test_wins_are_rows(self):
        offer1 = candidate("neu", 1, 0.8)
        row = {
            "key": [1, 0],
            "ink": {"text": offer1},
            "text": ["abc"],
            "sonnet": ["abc"],
            "first": ["abc"],
        }
        q = ranking([row, dict(row, key=[2, 0], ink={"text": None})], "text", "ink")
        out = assess(q, {(1, 0): ["neu", "gut"]}, "text", "ink")
        self.assertEqual(
            (out["insert"], out["replace"], out["win"], out["win_on_three"]),
            (1, 1, 1, 1),
        )
        with self.assertRaises(ValueError):
            assess([dict(row, sonnet=["neu"])], {(1, 0): ["neu"]}, "text", "ink")


class TestWritingLine(unittest.TestCase):
    def test_half_open(self):
        b = {1: (0, 0, 10, 80), 2: (5, 10, 15, 30), 3: (2, 1, 8, 8)}
        self.assertEqual(select(b, 5, 11), 1)
        self.assertEqual(select(b, 6, 11), 2)
        self.assertIsNone(select(b, 0, 5))

    def test_neighbours(self):
        b = {
            0: (0, 20, 10, 40),
            1: (10, 10, 20, 30),
            2: (20, 10, 30, 30),
            3: (2, 45, 12, 50),
        }
        self.assertEqual(offset(b, 0), 0.5)
        self.assertIsNone(offset({0: b[0], 1: b[1], 3: b[3]}, 0))
        for j in range(4, 8):
            b[j] = (j * 10, 10, j * 10 + 10, 30)
        for j in range(8, 20):
            b[j] = (j * 10, 100, j * 10 + 10, 120)
        self.assertEqual(offset(b, 0), 0.5)

    def test_scale(self):
        b = {0: (0, 20, 10, 40), 1: (10, 10, 20, 30), 2: (20, 10, 30, 30)}
        self.assertEqual(
            offset(b, 0),
            offset({k: tuple(5 * x + 3 for x in v) for k, v in b.items()}, 0),
        )

    def test_conditional_vs_shape(self):
        x = np.array(
            [
                [0, 0, 0.5, 3, 1],
                [1, 1, -0.5, 3, 1],
                [2, 0, 0.4, 2, 1],
                [2, 1, -0.2, 3, 1],
            ]
        )
        v = units(np.array([[1, 0], [0, 1], [0, 2], [1, 0]]))
        out = score(classify(x, v, [0, 1], [2]))
        self.assertEqual(out["local"]["balanced"], 1)
        self.assertEqual(out["shape"]["balanced"], 0)
        with self.assertRaises(ValueError):
            classify(x, v, [0, 1], [1, 2])
        with self.assertRaises(ValueError):
            units(np.array([[0.0, 0.0]]))

    def test_more_components_than_pairs(self):
        rows = {
            (1, 1): [(0, "für", 0, 9), (1, "für", 9, 19)],
            (1, 2): [(0, "ii", 0, 8)],
        }
        t = {"key": [1, 1], "x": 8, "local": "für", "cosine": 0.98}
        offers = [t, t, dict(t, x=19), dict(t, key=[1, 2])]
        a = hits(rows, offers, "local", 0.98)
        self.assertEqual(
            [
                a[k]
                for k in (
                    "target",
                    "predicted",
                    "correct",
                    "positions",
                    "positions_covered",
                    "components",
                    "outside",
                )
            ],
            [1, 2, 1, 2, 1, 4, 2],
        )
        self.assertEqual(hits(rows, offers, "local", 0.99)["predicted"], 0)

    def test_additional_hits(self):
        row = {"ref": ["nicht"], "first": [], "text": ["nicht"], "image": ["für"]}
        data = {
            "offers": [
                {"key": [1, 2], "local": "nicht"},
                {"key": [1, 2], "local": "für"},
            ]
        }
        d = comparison(data, {(1, 2): row}, {(1, 2): [(0, "nicht", 1, 9)]})
        self.assertEqual(d["first"]["new_hits"], 1)
        self.assertEqual(d["text"]["new_hits"], 0)
        self.assertEqual(d["text"]["new_false"], 1)
        self.assertEqual(d["image"]["new_false"], 0)


if __name__ == "__main__":
    unittest.main()
