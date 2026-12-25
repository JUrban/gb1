import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import order50
import reason50 as q
import replay50 as r
from strips50 import render
from tails50 import spread


def span(k, tex):
    return r.Span(k, k, r.norm(tex))


class Boundaries(unittest.TestCase):
    def test_chain_and_gap(self):
        spans = [
            span(k, s) for k, s in enumerate(["<", r"(a,b)\&<", r"(b,c)\to<", "(a,c)"])
        ]
        (merged,) = r.merge(spans, "less")
        self.assertEqual(merged.symbols, r.norm(r"<(a,b)\&<(b,c)\to<(a,c)"))
        self.assertEqual(r.merge([spans[0], spans[2]], "less"), [spans[0], spans[2]])
        self.assertEqual(len(r.merge(spans, "strict")), 4)
        with self.assertRaises(ValueError):
            r.merge(spans[::-1], "less")

    def test_true_neighbours(self):
        spans = [span(1, "A"), span(2, "(B)")]
        self.assertEqual(r.merge(spans, "less"), spans)
        self.assertEqual(len(r.merge(spans, "adjacent")), 1)

    def test_same_symbols_in_each_mode(self):
        for sides in r.load().values():
            for spans in sides:
                before = [t for s in spans for t in s.symbols]
                for mode in ("less", "adjacent"):
                    after = [t for s in r.merge(spans, mode) for t in s.symbols]
                    self.assertEqual(before, after)

    def test_both_directions(self):
        a, b = span(2, "A"), span(3, "B")
        self.assertEqual(r.align([a, b], [b]), [(a, None), (b, b)])
        self.assertEqual(r.align([b], [a, b]), [(None, a), (b, b)])
        self.assertEqual(r.align([], []), [])

    def test_scope_survives(self):
        self.assertNotEqual(r.norm(r"\overline{A}(a)"), r.norm(r"\overline{A(a)}"))
        self.assertEqual(r.norm(r"\overline{A}"), r.norm(r"\bar A"))

    def test_strict_and_rejoined(self):
        s = r.report()
        self.assertEqual(s["selection"], {"rows": 61, "words": 361})
        self.assertEqual(
            s["strict"]["total"],
            {
                "key": 42,
                "read": 39,
                "exact": 28,
                "changed": 11,
                "missing": 3,
                "extra": 0,
            },
        )
        self.assertEqual(
            s["less"]["total"],
            {
                "key": 38,
                "read": 39,
                "exact": 30,
                "changed": 8,
                "missing": 0,
                "extra": 1,
            },
        )
        self.assertEqual(s["adjacent"], s["less"])

    def test_note_alone_breaks_matching(self):
        m = ("m", ("A",))
        a, b = ("w", "one"), ("w", "two")
        self.assertEqual(
            order50.collate.align_mixed([m, a, b], [a, b, m]),
            [(0, None), (1, 0), (2, 1), (None, 2)],
        )

    def test_project_alignment(self):
        s = order50.run()
        self.assertEqual(s["layout_word_edits"], 19)
        for k, ans in {
            "as_typed_layout": (28, 9, 5, 2, 37),
            "as_typed_note_after": (28, 10, 4, 1, 42),
            "joined_layout": (29, 8, 1, 2, 35),
            "joined_note_after": (30, 8, 0, 1, 18),
        }.items():
            st = s["results"][k]["all"]
            self.assertEqual(
                (st["exact"], st["off"], st["unread"], st["extra"], st["wrong"]), ans
            )
            self.assertEqual(
                (st["symbols"], st["read"], st["word_edits"]), (306, 39, 18)
            )
            self.assertEqual(st["n"], sum(ans[:3]))
        for a, b in [
            ("as_typed_layout", "as_typed_note_after"),
            ("joined_layout", "joined_note_after"),
        ]:
            changed = [
                p
                for p in r.PAGES
                if s["results"][a]["pages"][p] != s["results"][b]["pages"][p]
            ]
            self.assertEqual(changed, [53])


class Reasoning(unittest.TestCase):
    def test_two_different_proofs_of_the_constraint(self):
        for bits in map("".join, product("01", repeat=4)):
            self.assertEqual(not q.failures(bits), bits == bits[::-1])
        self.assertIn("0010", q.failures("0001"))
        self.assertIn("1000", q.failures("1110"))

    def test_direction_and_count_both_help(self):
        s = q.contrast53()
        self.assertEqual(len(s["no_count"]["both_and_growth"]), 5)
        t = s["four_arguments"]
        self.assertEqual(
            (t["pairs"], t["growth_only"], t["both_tautologies"]), (70, 13, 6)
        )
        self.assertEqual(t["both_and_growth"], ["0000/1111"])
        self.assertFalse(q.grows("0110", "1001"))

    def test_only_one_copy_changed(self):
        u = r.norm(r"<(a,b)\&<(b,c)\to<(a,c)")
        actual = q.argument53("c", "a", u)
        self.assertNotEqual(actual, r.norm(r"<(a,b)\&<(b,a)\to<(a,c)"))
        self.assertEqual(actual, r.norm(r"<(a,b)\&<(b,a)\to<(a,a)"))

    def test_dummies_are_not_identified(self):
        for var in "yz":
            self.assertEqual(
                [
                    s
                    for s in map("".join, product("cr", repeat=3))
                    if q.instantiate(s, var) == q.universal(var)
                ],
                ["ccc", "rrr"],
            )
        self.assertEqual(q.free("x", "y"), ["y"])
        self.assertEqual(q.free("y", "x"), ["x"])
        self.assertFalse(q.free("x", "x"))
        self.assertFalse(q.free("y", "y"))
        self.assertNotEqual(q.statement("x", "x"), q.statement("y", "y"))

    def test_brackets(self):
        self.assertFalse(q.balanced(")("))
        self.assertFalse(q.balanced("(()"))
        self.assertTrue(q.balanced("(())()"))
        for row in q.run()["118"]["outer_close"].values():
            self.assertEqual(
                row,
                {
                    "key_balanced": False,
                    "reading_balanced": True,
                    "only_difference": True,
                },
            )

    def test_public_cases(self):
        t = q.run()
        for side, expected in [
            ("key", (["0001", "1110"], "xx", "ccc")),
            ("reading", (["0000", "1111"], "yy", "rrr")),
        ]:
            d = t[side]
            self.assertEqual((d["53.01_03"], d["118.08"], d["118.09"]), expected)
            self.assertEqual(
                d["53.08_to_11"],
                {"replace": ["c", "a"], "replacements": 2, "exact": True},
            )
            self.assertEqual(d["30.13"], ["FRF"])
        bands = t["exploratory_length"]
        self.assertEqual(
            [
                (b["exact"], b["changed"], b["extra"], b["symbol_edits"])
                for b in bands.values()
            ],
            [(18, 0, 0, 0), (5, 1, 1, 5), (7, 7, 0, 17)],
        )

    def test_export_guard(self):
        with self.assertRaises(ValueError):
            render(Path(__file__).resolve().parent)
        with TemporaryDirectory() as d, self.assertRaises(FileExistsError):
            render(Path(d))

    def test_tail_measure_and_blank(self):
        im = np.zeros((60, 80))
        box = (0, 0, 0, 70, 60)
        with self.assertRaises(ValueError):
            spread(im, box, 10)
        im[10:21, 10:70] = 30
        self.assertEqual(spread(im, box, 10), 10)
        im[59, 25] = 60
        self.assertEqual(spread(im, box, 10), 10)


if __name__ == "__main__":
    unittest.main()
