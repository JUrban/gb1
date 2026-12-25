import unittest
from patch_reader import apply


def op(old, new, kind="alt"):
    return dict(old=old, new=new, kind=kind, why="test")


class Patches(unittest.TestCase):
    def test_patch_preserves_detached_symbols(self):
        new, stats = apply("alte wort ¤ .", "  raw   : altes wort ¤ .", [op("alte", "altes", "raw"),
                            op("¤ .", "¤."), op("wort", "wort.")])
        self.assertEqual(new["strict"], "altes wort ¤ .")
        self.assertEqual(stats["accepted_raw"], 1)
        self.assertEqual(stats["reject_punctuation"], 1)

    def test_reject_ambiguous_missing_or_unsubstantiated(self):
        first = "die formel und die regel"
        x, stats = apply(first, "  raw   : die formel und die regel", [
            op("die", "der"), op("formel", "formeln"), op("regel", "regeln", "raw"), op("und", "")])
        self.assertEqual(x["strict"], first)
        self.assertEqual(len([k for k in stats if k.startswith("reject_")]), 4)

    def test_disjoint_replacements_apply_to_original_coordinates(self):
        x, stats = apply("ein zwei drei", "  alt 2 : eins oder zwei dritte", [
            op("ein", "eins oder"), op("drei", "dritte")])
        self.assertEqual(x["strict"], "eins oder zwei dritte")
        self.assertEqual(stats["accepted_alt"], 2)

    def test_overlapping_changes_are_both_rejected(self):
        x, stats = apply("ein zwei", "  alt 2 : eins zwo", [op("ein", "eins"), op("ein zwei", "eins zwo")])
        self.assertFalse(x["changes"])
        self.assertEqual(stats["reject_overlap"], 2)
