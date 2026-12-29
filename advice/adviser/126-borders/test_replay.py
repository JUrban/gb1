import unittest

import replay107 as a
import replay108 as b


class PrintChecks(unittest.TestCase):
    def test_exact_change(self):
        old = "a) [$a) x$?]"
        new = "a) $x$"
        pieces = old, new, "x", "a)"
        a.check_pair(old, new, pieces)
        for bad in ("", "a) a) $x$", "a) $x$ and", "a) $z$"):
            with self.assertRaises(ValueError):
                a.check_pair(old, bad, pieces)

    def test_unique_removal(self):
        old = dict(text="[$A$?] [$B$?]", doubtful_formulas=2)
        new = dict(text="[$A$?] $B$", doubtful_formulas=1)
        self.assertEqual(b.mark(old, new), ("[$B$?]", "$B$"))
        for bad in (dict(new, text="[$B$?] $A$"), dict(new, doubtful_formulas=2),
                    dict(new, text="$A$ $B$"), dict(new, text="[$A$?] $C$")):
            with self.assertRaises(ValueError):
                b.mark(old, bad)

    def test_three_versions(self):
        old = "".join("\n## " + section + ". heading\n" +
                      ("[$A$?]" if section in "DEF" else "other") for section in "ABCDEFG")
        new = old.replace("[$A$?]", "$A$")
        changes = [("[$A$?]", "$A$")]
        b.verify_render(old, new, changes)
        with self.assertRaises(ValueError):
            b.verify_render(old, old.replace("[$A$?]", "$A$", 2), changes)
        with self.assertRaises(ValueError):
            b.verify_render(old, new.replace("other", "altered", 1), changes)
