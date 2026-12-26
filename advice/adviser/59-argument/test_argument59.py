"""Check address boundaries, an independent alignment recurrence and image controls."""

import json
import os
from functools import lru_cache
from itertools import product
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from boundary59 import clear_pairs, cost
from choices59 import CHOICES, GAPS, SECONDARY
from division59 import ordered
from paired59 import changes
from score59 import PAGES, apply, key, machine, pieces, sites
from search59 import density, locate, peaks, surface
from stroke59 import protrusion


def recursive(r, h, allowed, split, k, gap):
    @lru_cache(None)
    def finish(i, j, c):
        if i == len(r):
            return 0
        if j == len(h):
            return len(r) - i
        options = [
            1 + finish(i + 1, j, c),
            1 + finish(i, j + 1, c),
            (r[i] != h[j]) + finish(i + 1, j + 1, c),
        ]
        if j + 1 < len(h) and j + 1 in allowed and r[i] == h[j] + h[j + 1]:
            options.append(finish(i + 1, j + 2, c))
        if split and i + 1 < len(r) and r[i] + r[i + 1] == h[j]:
            options.append(finish(i + 2, j + 1, c))
        if c and i:
            options.extend(finish(i, t, c - 1) for t in range(j + gap, len(h) + 1))
        return min(options)

    return min(finish(0, j, k) for j in range(len(h) + 1))


def saved(name):
    return json.loads(Path(__file__).with_name(name + ".json").read_text())


class Boundaries(TestCase):
    def test_no_free_fuzzy_or_cascaded_changes(self):
        self.assertEqual(cost(["ab"], ["a", "b"], {1}), 0)
        self.assertEqual(cost(["a", "b"], ["ab"], splits=True), 0)
        self.assertEqual(cost(["abc"], ["a", "b", "c"], {1, 2}), 1)
        self.assertEqual(cost(["ac"], ["a", "b"], {1}), 1)
        self.assertEqual(cost(["ab"], ["a", "b"]), 1)

    def test_punctuation(self):
        self.assertEqual(clear_pairs("[Natur?] gemässe. der ¤ Satz ⟨…⟩ an, sich"), {1})
        self.assertEqual(clear_pairs("eins\nzwei [drei,?] vier"), {1, 2})

    def test_small(self):
        strings = [x for n in range(4) for x in product(("a", "b", "ab"), repeat=n)]
        for r in strings:
            for h in strings:
                self.assertEqual(cost(r, h, cuts=1, gap=2), pieces(r, h, 1, 2)[0])
                for joins, split in ((range(1, len(h)), True), ({1}, False)):
                    self.assertEqual(
                        cost(r, h, joins, split, 1, 2),
                        recursive(r, h, joins, split, 1, 2),
                    )

    def test_free_cut_uses_physical_length(self):
        r = ["a", "b", "c", "d"]
        for n in (14, 15):
            h = ["ab"] + ["x"] * n + ["cd"]
            self.assertEqual(cost(r, h, splits=True) == 0, n == 15)

    def test_sites(self):
        loc = {k for p in PAGES for k in sites(p, machine(p))}
        self.assertEqual(len(loc), len(CHOICES))
        self.assertEqual((len(loc - SECONDARY - GAPS), len(GAPS)), (14, 5))
        self.assertEqual(changes(), {"last": ["grösste"], "axioms": ["zunächst"]})

    def test_address(self):
        self.assertEqual(apply(list("abc"), [(2, 3, []), (1, 1, ["z"])]), list("azb"))
        with self.assertRaises(ValueError):
            apply(list("abc"), [(0, 2, []), (1, 2, [])])

    def test_fences(self):
        with self.assertRaises(ValueError):
            machine(11)
        with self.assertRaises(ValueError):
            density(1095)
        with (
            patch.dict(os.environ, {"GB_NO_1927": "1"}),
            self.assertRaises(RuntimeError),
        ):
            key()

    def test_order(self):
        r = ["der", "hausbau", "hier"]
        for phrase, n in [("haus bau", 1), ("bau haus", 0), ("haus haus", 0)]:
            h = ["der", *phrase.split(), "hier"]
            self.assertEqual(ordered(r, h), n)
            self.assertEqual(ordered(h, r), n)

    def test_control(self):
        a = saved("score")
        b = saved("boundary")
        c = saved("paired")
        self.assertEqual(a["words"], 883)
        for p in map(str, PAGES):
            self.assertEqual(b["pages"][p]["strict"], a["pages"][p]["base"])
            self.assertEqual(
                c["pages"][p]["ink"][0], a["pages"][p]["joint_costs"]["after"][1]
            )
        self.assertEqual(b["total"]["either"], b["total"]["either_after_three"])
        self.assertEqual(c["total"]["base"], [101, 89])


class Imaging(TestCase):
    def test_translation(self):
        t = np.eye(15, dtype=np.float32)
        x = np.zeros((100, 100), dtype=np.float32)
        x[33:48, 60:75] = t
        mat = surface(x, t, (1,))
        v, u, w = next(peaks(mat, (0, 0), None))
        self.assertAlmostEqual(v, 1, places=5)
        self.assertEqual((u, w), (134, 80))

    def test_query_exclusion_and_suppression(self):
        x = np.zeros((64, 64), dtype=np.float32)
        x[5, 5] = 1
        x[5, 30] = 0.9
        x[5, 31] = 0.8
        x[5, 43] = 0.7
        x[5, 44] = 0.6
        self.assertEqual(
            [(u, v) for _, u, v in peaks(x, (0, 0), (10, 10))], [(62, 10), (88, 10)]
        )

    def test_target(self):
        box = {"a": (9, (10, 30, 30, 50))}
        self.assertEqual(locate([(1, 8, 20, 40), (0.9, 9, 42, 62)], "a", box), 2)
        self.assertEqual(locate([(1, 9, 43, 40)], "a", box), 101)

    def test_reflection(self):
        x = np.zeros((40, 40), bool)
        x[2:38, 10:12] = True
        x[19:22, 10:25] = True
        self.assertEqual(protrusion(x), protrusion(np.fliplr(x))[::-1])
        self.assertGreater(protrusion(x)[0], protrusion(x)[1])
        with self.assertRaises(ValueError):
            protrusion(np.zeros_like(x))
