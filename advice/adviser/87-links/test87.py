"""Regression checks on the visible boundary, retrieval and the L71 witness."""

import json
import tempfile
from itertools import product
from pathlib import Path
from unittest import TestCase

import cv2
import numpy as np

import edge87
import fork87 as f
import links87 as q


class TestBoundary(TestCase):
    def test_only_add_below(self):
        rgb, h = edge87.extend()  # checks equality on the original height
        counts = edge87.measure(rgb, h)
        self.assertEqual(counts, json.loads((q.HERE / "edge.json").read_text()))
        self.assertEqual((counts["wholly_below"], counts["crossing"]), (8, 5))
        self.assertEqual(sum(r["below"] for r in counts["parts"]), counts["ink_below"])
        self.assertTrue(any(r["box"][:2] == [684, 2806] for r in counts["parts"]))
        with self.assertRaises(ValueError):
            edge87.save_strips(q.HERE / "bad", rgb, h)
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "strips"
            edge87.save_strips(out, rgb, h)
            old = cv2.imread(str(out / "original.png"))
            new = cv2.imread(str(out / "bottom.png"))
            np.testing.assert_array_equal(old, new[:195])

    def test_ranking(self):
        boxes = [(28, 1, 2, 20, 20), (28, 40, 4, 22, 20), (62, 2, 4, 20, 24)]
        model = {s: (b, 0, None) for s, b in zip("abc", boxes, strict=True)}
        # Deliberate tie. First item in coordinate order wins.
        rows = [(b, {s: (1.0, 0.2) for s in model}) for b in reversed(boxes)]
        got = q.rankings(rows, model, 0)
        self.assertEqual(got["c"]["hits"]["b"]["page_rank"], 2)
        self.assertEqual(got["a"]["hits"]["b"]["page_total"], 1)
        self.assertEqual(got["b"]["hits"]["c"]["rank"], 2)
        with self.assertRaises(ValueError):
            q.rankings(rows + rows, model, 1)
        with self.assertRaises(ValueError):
            q.scan(({"page": 25}, {}))

    def test_originals(self):
        inventory, *records = map(
            json.loads, (q.HERE / "links.jsonl").read_text().splitlines()
        )
        pages = q.manifest()
        self.assertEqual(len(pages), 119)
        self.assertEqual(inventory["components"], 30915)
        model = q.anchors(pages, q.ANCHORS | q.POST)
        for k, (box, d, _) in model.items():
            self.assertEqual(list(box), inventory["anchors"][k]["box"])
            self.assertEqual(d, 0)
        self.assertEqual(len(records), 12)
        for m in q.METHODS:
            record = next(
                r for r in records if r["query"] == "62.15" and r["method"] == m
            )
            self.assertEqual(record["hits"]["28.22"]["rank"], 4)
            self.assertEqual(record["hits"]["28.22"]["page_rank"], 1)
            self.assertEqual(
                record["hits"]["28.17"]["page_rank"], 10 if m == "chamfer" else 12
            )


class TestFork(TestCase):
    def test_independent_kripke_semantics(self):
        # A leaf sees itself. The root sees the entire frame.
        for x, y in product(f.VALUES, repeat=2):
            value = sum(
                node
                for node, future in [(1, 1), (2, 2), (4, 7)]
                if (future & x & ~y) == 0
            )
            self.assertEqual(f.imp(x, y), value)
        self.assertEqual({x for x in f.VALUES if f.neg(f.neg(x)) == x}, set(f.REGULAR))

    def test_mixed_step(self):
        self.assertEqual(f.check(), json.loads((q.HERE / "fork.json").read_text()))
        self.assertEqual(f.imp(f.L, f.ZERO), f.R)
        self.assertEqual(f.circle(f.L, f.R), f.TOP)
        self.assertEqual(f.vee(f.L, f.R), f.U)
        self.assertEqual(f.eliminate(f.circle, f.L, f.R, f.U), f.U)
        self.assertTrue(
            all(
                f.circle(a, f.imp(a, b)) == f.TOP
                for a, b in product(f.REGULAR, repeat=2)
            )
        )
        for x, y in product(f.VALUES, repeat=2):
            # III3 with the other join as consequent has both premises
            # designated and reduces exactly to the comparison implication.
            for op, other in [(f.circle, f.vee), (f.vee, f.circle)]:
                self.assertEqual(
                    f.eliminate(op, x, y, other(x, y)), f.imp(op(x, y), other(x, y))
                )
