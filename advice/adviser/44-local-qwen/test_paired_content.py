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
        self.assertEqual((c["fallback"], c["strict_marks"], c["strict_same_count"]), (1, 1, 7))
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


if __name__ == "__main__":
    unittest.main()
