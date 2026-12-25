"""Synthetic and geometry-only checks. No manuscript answer keys."""

import itertools
import json
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from echoes import audit
from layout import geometry, presentation
from map_page import spaced
from replay import evaluate, sequence


class Ownership(unittest.TestCase):
    def setUp(self):
        self.rows = {
            0: SimpleNamespace(cc=[1, 2, 3], x0=0, y0=0, x1=90, y1=11),
            1: SimpleNamespace(cc=[4], x0=0, y0=14, x1=90, y1=25),
            2: SimpleNamespace(cc=[5], x0=0, y0=28, x1=90, y1=39),
        }
        self.s = np.array(
            [
                [0, 0, 0, 0, 0],
                [0, 2, 5, 8, 28],
                [35, 1, 7, 8, 30],
                [80, 1, 6, 10, 35],
                [42, 15, 12, 10, 58],
                [11, 28, 8, 10, 37],
            ]
        )

    def test_once_vs_extra(self):
        d = geometry(self.rows, self.s, 10, (100, 60))
        self.assertEqual((d["assigned"], d["repeated"], d["extra"]), (188, 188, 376))
        self.assertEqual([a["rows"] for a in d["pairs"]], [[0, 1], [0, 2]])
        self.assertEqual(
            geometry(self.rows, self.s, 10, (100, 60), 0, 0)["repeated"], 0
        )

    def test_full_visibility(self):
        _, vis, *_ = presentation(self.rows, self.s, 10, (100, 60), 0, 12)
        self.assertEqual(vis[1], {0, 1})
        self.assertEqual(vis[2], {0})

    def test_counts(self):
        data = json.loads(Path(__file__).with_name("results.json").read_text())
        self.assertEqual(sum(r["rows"] for r in data.values()), 404)
        self.assertEqual(sum(len(r["pairs"]) for r in data.values()), 104)

    def test_spaced(self):
        levels = spaced([1, 1, 4, 98, 99], 100)
        self.assertTrue(all(b > a for a, b in itertools.pairwise(levels)))


class Repetition(unittest.TestCase):
    def test_real_repeat(self):
        text = {0: "nur in diesem System", 1: "in diesem System"}
        log = list(audit(text, {"pairs": []}))
        self.assertTrue(log[0]["entire"])
        self.assertEqual(len(sequence(9, text, log, "overlap")), 7)
        self.assertEqual(len(sequence(9, text, log, "text")), 4)
        log = list(audit(text, {"pairs": [{"rows": [0, 1], "owned": [3, 0]}]}))
        self.assertEqual(len(sequence(9, text, log, "overlap")), 4)

    def test_heading(self):
        rows = {i: "wort" + str(i) for i in range(7)}
        s = sequence(20, rows, [], "order20")
        self.assertEqual(s, [rows[i] for i in (0, 1, 3, 5, 4, 2, 6)])
        self.assertEqual(sorted(s), sorted(rows.values()))

    def test_frozen_windows(self):
        for early, ids, n in [
            (True, range(1, 12), 2209),
            (True, range(1, 12), 2207),
            (False, (13, 20, 21, 90), 573),
            (False, (13, 20, 21, 90), 575),
        ]:
            data = {p: ({i: "abc" for i in range(6)}, []) for p in ids}
            key = [
                {
                    "page": p,
                    "text": "abc "
                    * (n - len(ids) + 1 + int(early) if p == min(ids) else 1),
                }
                for p in ids
                if p != 5 and p != 11
            ]
            if early:
                key[0]["text"] += "abc"
            scores = evaluate(data, key, early)
            self.assertEqual(sum(r["n"] for r in scores.values()), n)
            self.assertEqual(
                scores[4 if early else 20]["scores"]["original"][0], 12 if early else 6
            )


class OrderBounds(unittest.TestCase):
    def test_limit(self):
        from order_cost import bounds

        data = {1: {"tokens": {0: ["b"], 1: ["a"], 2: ["b"]}, "pairs": [(0, 1)]}}
        x = bounds(["a", "b", "a", "b"], data, [1])
        self.assertEqual(x["irrecoverable_by_permutation"], 1)
        self.assertEqual(x["in_order"], [1, 1])

    def test_all_orders(self):
        import random
        from itertools import chain

        from score1927 import infix, not_found

        from order_cost import optimum

        def paths(i, n, edges):
            if i == n:
                yield ()
                return
            for rest in paths(i + 1, n, edges):
                yield (i, *rest)
            for a, b in edges:
                if a != i:
                    continue
                q = list(range(a, b + 1))
                for order in [q[1:] + q[:1], q[-1:] + q[:-1], [b, *q[1:-1], a]]:
                    for rest in paths(b + 1, n, edges):
                        yield (*order, *rest)

        rng = random.Random(18)
        for _ in range(100):
            n = rng.randrange(1, 7)
            rows = {i: rng.choices("abc", k=rng.randrange(4)) for i in range(n)}
            edges = [
                (i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.45
            ]
            ref = rng.choices("abc", k=rng.randrange(9))
            values = []
            for path in paths(0, n, edges):
                hyp = list(chain.from_iterable(rows[k] for k in path))
                values.append((infix(ref, hyp)[0], not_found(ref, hyp)))
            self.assertEqual(
                optimum(ref, rows, edges), [min(x) for x in zip(*values, strict=True)]
            )


if __name__ == "__main__":
    unittest.main()
