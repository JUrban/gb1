"""Tests for physical addresses. Use only synthetic rows and temporary files."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from audit import F, audit, counts, deletions, original_marks
from marks import X, Y, apply


class Addresses(unittest.TestCase):
    def setUp(self):
        self.base = [dict(pg="P", row=3, k=i, text="¤") for i in [1, 2]]
        self.marks = original_marks({"holder": self.base})
        self.edits = {"P": [dict(row=3, op="delete", where="2")]}

    def test_folder(self):
        with TemporaryDirectory() as d, patch.object(F.C, "a", F.C.Ctx()):
            root = Path(d)
            for folder in ("lines", "readings_corrected_layout_marked", "applied", "second/page1"):
                (root / folder).mkdir(parents=True)
            (root / "pages.json").write_text(json.dumps([{"name": "P"}]))
            (root / "map.json").write_text(json.dumps({"P": 1}))
            (root / "lines/P.json").write_text(json.dumps({"lines": [{"line": 3}]}))
            row = dict(line=3, lm_text="¤ ¤", layout_sources=[["P", 3, 1], ["P", 3, 2]])
            (root / "readings_corrected_layout_marked/P.json").write_text(json.dumps({"lines": [row]}))
            (root / "applied/P.json").write_text(json.dumps({"tokens": apply((X, Y))}))
            text = f"r03\tformula\t1\t{Y}\t98\n" + "r03\tdelete\t2\t\t99\n" + "r03\tformula\t8\t$X$\t90\n"
            (root / "second/page1/edits.tsv").write_text(text)
            before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            results = audit(d, root / "applied", [str(root/"second")], str(root/"map.json"), legacy=True)
            self.assertEqual(before, {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})
            self.assertEqual(results["long_same_conflict"], 1)
            self.assertEqual(results["long_same_at_deleted_mark"], 1)
            self.assertEqual(results["skipped"], 1)

    def test_explicit_delete_on_another_page(self):
        args = (apply((X, Y)), apply((Y, "")), "holder", {"P"}, self.marks, deletions(self.edits, {}))
        fixed = counts(*args)
        self.assertEqual(fixed["long_different_same_address"], 1)
        self.assertEqual(fixed["long_missing"], 1)
        self.assertEqual(fixed["all_same_at_deleted_mark"], 0)
        c = counts(*args, legacy=True)
        self.assertEqual(c["long_same_conflict"], 1)
        self.assertEqual(c["all_same_at_deleted_mark"], 1)
        self.assertEqual(c["long_missing"], 1)
        self.assertFalse(counts(apply((X, Y)), [], "holder", {"other"}, self.marks, set()))

    def test_original_and_inserted(self):
        a, b = apply((X, Y)), apply((X, Y))
        b[1].update(k=None, anchor=(3, 2))
        c = counts(a, b, "holder", {"P"}, self.marks, set())
        self.assertEqual(c["long_same_same_address"], 1)
        self.assertEqual(c["long_same_unclear_address"], 1)
        self.assertNotIn("all_same_conflict", c)

    def test_skipped_duplicate_and_range(self):
        self.assertFalse(deletions(self.edits, self.edits))
        for where in ("2-3", "after 2", "0"):
            self.assertFalse(deletions({"P": [dict(row=3, op="delete", where=where)]}, {}))
        self.assertFalse(original_marks({"a": self.base, "b": self.base}))
        self.edits["P"].append(dict(row=3, op="formula", where="2"))
        self.assertFalse(deletions(self.edits, {}))


if __name__ == "__main__":
    unittest.main()
