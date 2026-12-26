"""Synthetic checks and a reconstruction of the evaluator's 179-item key."""

import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path

import numpy as np

import cases55 as c
import local55 as loc
import masked55 as masked
import score55 as s

sys.path.insert(0, str(c.HERE.parent / "52-merge"))
from mandatory import required


class Placement(unittest.TestCase):
    def test_forced_edges(self):
        seqs = [
            seq
            for n in range(3)
            for seq in product(("rot", "blau", "rotblau", c.tr.MARK), repeat=n)
        ]
        for a, b in product(seqs, repeat=2):
            must = required(a, b)[2]
            self.assertEqual(
                c.singles(a, b), {i: j for i, u, j, v in must if u - i == v - j == 1}
            )

    def test_crossing_rows(self):
        rows = {
            (0, 1, 1): {"chain": ("rot",), "a1": ()},
            (0, 1, 2): {"chain": (), "a1": ("blau",)},
        }
        self.assertEqual(
            list(c.page_edges(rows, sorted(rows), "a1")),
            [("dispute", "different_rows", None)],
        )

    def test_missing_or_changed_address(self):
        q = c.Pair((0, 1, 1), 0, 0)

        def check(z):
            return s.evaluate(q, ("rot",), ("blau",), z, {})

        self.assertEqual(check(("gold", "gold")).kind, "unpaired")
        self.assertEqual(check(("rot", "blau")).kind, "different_index")
        self.assertEqual(check((c.tr.MARK,)).kind, "not_word")
        self.assertTrue(check(("gold",)).anchored)
        self.assertFalse(
            s.anchored(("rot", "ist"), ("blau", "ist"), ("gold", "war"), 0, 0, 0)
        )
        self.assertTrue(
            s.anchored(("rot", "ist"), ("blau", "ist"), ("gold", "ist"), 0, 0, 0)
        )

    def test_distance_and_forms(self):
        self.assertEqual(s.distance("äpfel", "apfel"), 1)
        self.assertEqual(s.distance("", "rot"), 3)
        self.assertEqual(s.distance("kitten", "sitting"), 3)
        self.assertEqual(s.category("gulden", "buch", "büch"), "ending")
        self.assertEqual(s.category("gelb", "haus", "haustür"), "part")
        self.assertEqual(s.spread([("abcd", "cd", "ab")])["median_ratio"], 0.5)

    def test_evaluator_only(self):
        with tempfile.TemporaryDirectory() as dest:
            path = Path(dest) / "new.json"
            c.write_key(path, [])
            with self.assertRaises(FileExistsError):
                c.write_key(path, [])
        with self.assertRaises(ValueError):
            c.write_key(c.HERE / "test.json", [])

    def test_worker_key(self):
        rows, refs = c.archive()
        self.assertFalse(refs)
        pages = []
        for p in sorted({k[1] for k in rows}):
            keys = sorted(k for k in rows if k[1] == p)

            def flatten(name, keys=keys):
                return [
                    {"core": w, "addr": (page, r, i)}
                    for f, page, r in keys
                    for i, w in enumerate(rows[f, page, r][name])
                ]

            a, b = flatten("chain"), flatten("a1")
            pages.append(
                {
                    "name": p,
                    "A": a,
                    "B": b,
                    "rows": {k[1:]: rows[k]["chain"] for k in keys},
                    "classes": c.tr.classify(a, b),
                    "forced": c.tr.forced(
                        [t["core"] for t in a], [t["core"] for t in b]
                    ),
                }
            )
        worker = c.tr.build_key(pages, "unused")
        expected = {
            (
                *t["addr"],
                t["index"],
                t["sent"],
                t["words"]["first"],
                t["words"]["second"],
            )
            for t in worker
        }
        ours = c.key_data(rows, "a1", c.select(rows, "a1")[0]["dispute"])
        self.assertEqual(len(ours), 179)
        self.assertEqual(len({v["id"] for v in ours}), 179)
        for v in ours:
            w = {v["role"][i]: v["cand"][i] for i in "AB"}
            self.assertEqual(v["sent"].split().count("____"), 1)
            self.assertEqual(v["sent"].split()[v["nth"] - 1], "____")
            self.assertFalse({"place_word", "truth", "ref", "kind"} & v.keys())
            expected.remove(
                (v["page"], v["row"], v["nth"] - 1, v["sent"], w["chain"], w["a1"])
            )


class Retrieval(unittest.TestCase):
    def test_nearby(self):
        key = (0, 5, 1)
        rows = {key: {"chain": ("blau",), "a1": ("braun",)}}
        named = {
            k: {"rot", "blau", "braun"}
            for k in (key, (0, 4, 1), (0, 6, 1), (1, 5, 2), (0, 7, 1))
        }
        self.assertEqual(loc.nearby(key, rows, named), {"rot": [(0, 4, 1), (0, 6, 1)]})

    def test_distinct_rows(self):
        x = np.array([[1.0, 0.0], [1.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
        units = {(1, 0, 1): [0], (1, 1, 1): [1, 2], (1, 2, 1): [3]}
        out = loc.query((0, 1, 0), {"rot": [(0, 1, 1), (0, 1, 2)]}, 1, units, x, True)
        self.assertEqual(out["matches"], [(1.0, 1), (0.0, 3)])

    def test_hidden_query_and_rotations(self):
        rows = {
            (0, p, r): {"chain": ("rot",), "a1": ("rot",)}
            for p in (1, 4)
            for r in (1, 2, 3)
        }
        units = {(p, r, 1): [i] for i, (_, p, r) in enumerate(rows)}
        pos = [[p, r, 1, 0, 0, 0, r, 1] for _, p, r in rows]

        def first():
            return masked.predict(rows, units, pos, np.eye(6))[0]

        old = first()
        rows[0, 1, 1] = {"chain": ("blau",), "a1": ()}
        self.assertEqual(old, first())
        self.assertEqual(old[2]["component"], "rot")
        self.assertEqual(old[-1][1], 4)
        self.assertEqual(old[-2], (0, 4, 1))
        with self.assertRaises(ValueError):
            masked.rotate({(0, 1, 1): 4}, True)
