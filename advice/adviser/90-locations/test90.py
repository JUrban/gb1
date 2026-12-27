"""Regression checks for the information available at the time of the question."""

import csv
from unittest import TestCase

import numpy as np

import ask90 as q
import report90 as rpt
import score90 as s


class Tests(TestCase):
    def test_inventory(self):
        pairs, pages = q.c.inventory()
        self.assertEqual(len(pairs), 50)
        self.assertFalse(set(pages) & (q.c.s.edge.RESERVED | {68}))
        with (q.c.PREVIOUS / "controls.tsv").open() as stream:
            past = {r["word"] for r in csv.DictReader(stream, delimiter="\t")}
        self.assertFalse({w for p in pairs for w in p} & (past | set(q.c.s.OPTIONS)))

    def test_sample(self):
        by = {"a": ["1", "2", "3", "4", "5"], "b": ["6", "7", "8"]}
        source = dict(zip("12345678", "AABBCDAD", strict=True))
        self.assertEqual(q.banks("1", "a", "b", source, by), (["3"], ["6"]))
        self.assertEqual(q.banks("6", "a", "b", source, by), (["1"], ["7"]))
        self.assertEqual(
            q.banks("1", "a", "b", dict.fromkeys(source, "A"), by), ([], [])
        )

    def test_location(self):
        a = np.zeros((32, 96))
        a[:4, :] = 1
        a[12:20, 24:36] = 0.8
        b = a[:, ::-1]
        i = q.location(a, b)
        self.assertEqual(q.RECTS[i], (24, 12))
        self.assertEqual(i, q.location(b, a))
        self.assertAlmostEqual(q.contrast(a)[i], 0.8)
        np.testing.assert_allclose(q.contrast(a), -q.contrast(b))
        a[:4, :20] = 0
        self.assertEqual(q.location(a, b), i)

    def test_choice(self):
        self.assertEqual(s.vote(0.3, -0.3, 0), 0)
        self.assertEqual(s.vote(0.5, 0.501, 0.2), 0)
        self.assertEqual(s.vote(0.3, -0.3, 0.3), 1)
        self.assertEqual(s.vote(0.3, -0.3, -0.3), -1)
        self.assertEqual(s.vote(-0.3, 0.3, 0.3), -1)

    def test_symmetries(self):
        g = np.random.default_rng(901)
        v = g.random((40, 96))
        a, b = [(g.random(v.shape), g.random((32, 96))) for _ in range(2)]
        c = np.zeros((32, 96))
        where = q.location(a[1], b[1])
        x, y = q.RECTS[where]
        c[y : y + 8, x : x + 12] = 1
        r = s.measure(v, c, [a, b], 1, where)
        r2 = s.measure(v, c, [b, a], -1, where)
        m = s.measure(v, c[:, ::-1], [a, b], 1, where)
        for k in s.MODES:
            self.assertEqual(r[k], r2[k])
        self.assertEqual(r["asked"], -m["asked"])
        self.assertAlmostEqual(r["margin_real"], m["margin_mirror"])
        self.assertAlmostEqual(r["margin_blank"], m["margin_blank"])
        with self.assertRaises(ValueError):
            s.measure(v, c, [a, b], 1, (where + 1) % 12)

    def test_no_lower_access(self):
        # Change the withheld observation only. No effect on either
        # registered transform or on the requested location.
        g = np.random.default_rng(9)
        top = g.random((32, 51)).astype(np.float32)
        refs = {
            k: q.f.templates(g.random((39, 51)).astype(np.float32)) for k in ("A", "B")
        }
        args = (["A"], ["B"], refs)
        trials = [np.vstack((top, np.full((11, 51), v, np.float32))) for v in (0, 1)]
        self.assertEqual(*(q.ask(t[: round(0.75 * len(t))], *args) for t in trials))

    def test_two_stage_means(self):
        def row(g, side, credit):
            return dict(
                group=g,
                side=side,
                margin_real=0.0,
                margin_mirror=0.0,
                **dict.fromkeys(s.MODES, credit),
            )

        d = rpt.group(
            [row("first", "x", 1)] * 10 + [row("first", "y", -1), row("second", "z", 1)]
        )
        self.assertEqual(rpt.means(d["first"])[0], 0.5)
        self.assertEqual(rpt.means(d["second"], pad=True)[0], 0.75)
        self.assertEqual(rpt.combine(rpt.means(g) for g in d.values())[0], 0.75)
