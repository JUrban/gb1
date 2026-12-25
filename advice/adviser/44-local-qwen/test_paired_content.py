"""Artificial notation, graph joins, abstention and independent word-distance checks."""
from itertools import product
import json
import unittest

import editdistance

from paired_regions import Region
from paired_content import compare, edits, project, Diplomatic, Local, merge


def written(text, role="body", confidence="high"):
    return Diplomatic(text, role, confidence)


class Content(unittest.TestCase):
    def test_literal_and_word(self):
        a = project("Straße   A\u0308 $x+y$!", True)
        b = project("strasse ä¤!", False)
        self.assertEqual(a.literal, "Straße Ä ¤ !")
        self.assertNotEqual(a.literal, b.literal)
        self.assertEqual(a.words, b.words)
        self.assertEqual(a.marks, 1)
        self.assertFalse(a.flags)
        self.assertFalse(b.flags)

    def test_escaped_dollar_and_missing_end(self):
        self.assertEqual(project(r"$x\$y$,$z$", True).literal, "¤ , ¤")
        for sample in ("$open", "$$", "$ ? $", "¤"):
            self.assertIn("math", project(sample, True).flags)
        self.assertIn("math", merge([project("$eins", True), project("zwei$", True)]).flags)
        for token, flag in [("[…]", "gap"), ("[Wort?]", "doubt"), ("⟦alt⟧", "cancellation"),
                            ("⟨neu⟩", "addition"), ("[not clear]", "markup")]:
            self.assertIn(flag, project(token, True).flags)

    def test_counts_only(self):
        geometry = [Region(1, (0,)), Region(2, (0,)), Region(3, (1, 2)), Region(4, (3,)),
                    Region(5, (4,)), Region(6, (5,)), Region(7, (), (0, 0, 10, 10)),
                    Region(8, (6,)), Region(9, (7,)), Region(10, (8,))]
        regions = {1: written("Erstes"), 2: written("Beispiel"), 3: written("$x$ dort"),
                   4: written("[…] ⟦alt⟧"), 5: written("notiz", "discard"),
                   6: written("", "body", "low"), 7: written("Zusatz", "margin"),
                   8: written("eins"), 9: written(""), 10: written("A", "body", "low")}
        local = {0: Local("erstes", "erstes beispiel", "read"), 1: Local("¤", "¤", "context"),
                 2: Local("dort", "dort", "invalid"), 3: Local("anders", "anders", "read"),
                 4: Local("", "", "context"), 5: Local("", "", "context"),
                 6: Local("", "", "context"), 7: Local("fremd", "fremd", "read"),
                 8: Local("a", "b", "read")}
        summary = compare(list(range(9)), geometry, regions, local)
        self.assertNotIn("beispiel", json.dumps(summary))
        c = summary["all"]
        self.assertEqual((c["components"], c["proposals"], c["excluded"], c["eligible"]), (8, 9, 2, 6))
        self.assertEqual((c["exclude_gap"], c["exclude_cancellation"], c["exclude_nontext"]), (1, 1, 1))
        self.assertEqual(c["low_confidence"], 2)
        self.assertEqual((c["closer"], c["farther"], c["tied"]), (1, 1, 4))
        self.assertEqual((c["strict_exact"], c["strict_word_exact"], c["strict_both_blank"]), (1, 2, 1))
        self.assertEqual((c["strict_local_blank_only"], c["strict_astra_blank_only"]), (1, 1))
        self.assertEqual((c["strict_edits"], c["strict_denominator"], c["first_edits"]), (3, 6, 3))
        self.assertEqual((c["fallback"], c["strict_marks"], c["strict_same_count"]), (1, 1, 6))
        self.assertEqual(summary["single"]["components"], 6)
        self.assertEqual(summary["supplemental"]["nonblank"], 1)
        with self.assertRaises(ValueError):
            compare(list(range(9)), geometry, regions, dict(reversed(list(local.items()))))
        local[2] = Local("a", "b", "length")
        with self.assertRaises(ValueError):
            compare(list(range(9)), geometry, regions, local)

    def test_edit_distance(self):
        strings = [s for n in range(5) for s in product(("rot", "blau"), repeat=n)]
        for a, b in product(strings, repeat=2):
            self.assertEqual(edits(a, b), editdistance.eval(a, b))

    def test_components_by_normalized_distance(self):
        def one(a, b, d):
            return compare([0], [Region(1, (0,))], {1: written(a)}, {0: Local(b, d, "read")})["all"]
        c = one("a b c", "a", "a b c d e f")
        self.assertEqual((c["closer"], c["raw_farther"]), (1, 1))
        self.assertEqual((c["first_edits"], c["first_denominator"]), (2, 3))
        self.assertEqual((c["strict_edits"], c["strict_denominator"]), (3, 6))
        self.assertEqual(one("a b", "a", "a b c d")["tied"], 1)
        self.assertEqual(one("", "", "x")["farther"], 1)
        self.assertEqual(one("", "x", "")["closer"], 1)
        self.assertEqual(one("$x$", "¤", "¤")["strict_denominator"], 0)

    def test_formula_counts_and_boundaries(self):
        self.assertFalse(project("$(1,...,n)$", True).flags)
        self.assertEqual(project("[klar?]", True).flags, {"doubt"})
        self.assertEqual(project("[…]", True).flags, {"gap"})
        self.assertIn("gap", project("$x […] y$", True).flags)
        self.assertEqual(project("İstanbul", True).words, ("İstanbul".casefold(),))
        geometry = [Region(i+1, (i,)) for i in range(4)]
        regions = {1: written("[…]"), 2: written(r"\(x\)"), 3: written("$x$ $y$ $z$"), 4: written("")}
        local = {i: Local("", "", "context") for i in range(3)}
        local[3] = Local("¤ ¤", "¤ ¤", "context")
        c = compare(range(4), geometry, regions, local)["all"]
        self.assertEqual((c["math_comparable"], c["strict_same_count"]), (2, 0))
        self.assertEqual((c["first_shortfall"], c["first_shortfall_components"]), (3, 1))
        self.assertEqual((c["strict_excess"], c["strict_excess_components"]), (2, 1))

    def test_dispositions(self):
        extra = [Region(1, (), (0, 0, 6, 8)), Region(2, (), (0, 8, 6, 16))]
        records = {1: written("x", "margin"), 2: written("y", "rule")}
        c = compare([], extra, records, {})["supplemental"]
        self.assertEqual((c["role_rule"], c["nonblank_rule"], c["nonblank_margin"]), (1, 0, 1))
        g = [Region(1, (0,))]
        local = Local("", "", "context")
        for idx, rid, rec in [(True, 0, written("")), (1, False, written("")),
                              (1, 0, written("", "unmapped")), (1, 0, written("", "body", "unmapped"))]:
            with self.assertRaises(ValueError):
                compare([0], g, {idx: rec}, {rid: local})


if __name__ == "__main__":
    unittest.main()
