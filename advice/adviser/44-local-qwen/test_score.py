import json
from pathlib import Path
import tarfile
import tempfile
import unittest

import score


class MetricsTest(unittest.TestCase):
    def test_word_edits_include_omissions_and_insertions(self):
        counts = score.word_edits("a b c d", "a x c")
        self.assertEqual(counts, {"total": 2, "substitutions": 1, "deletions": 1, "insertions": 0})
        counts = score.word_edits("a", "a x")
        self.assertEqual(counts, {"total": 1, "substitutions": 0, "deletions": 0, "insertions": 1})

    def test_formula_counts_ignore_word_offsets_and_catch_real_moves(self):
        self.assertEqual(score.formula_edits("a ¤ b", "new a ¤ b"), {"added": 0, "removed": 0, "moved": 0})
        self.assertEqual(score.formula_edits("a ¤ b", "a b ¤"), {"added": 0, "removed": 0, "moved": 1})
        self.assertEqual(score.formula_edits("a ¤¤ b", "a ¤ b"), {"added": 0, "removed": 1, "moved": 0})
        self.assertEqual(score.formula_edits("a b", "a ¤ b"), {"added": 1, "removed": 0, "moved": 0})


class ArchiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tarfile.open(score.ARCHIVE) as archive:
            cls.historical, cls.historical_image, cls.expected, _ = score.archived_scores(archive)

    def test_historical_replay_is_exact(self):
        with tarfile.open(score.ARCHIVE) as archive:
            report = score.check_archive(archive, self.historical, self.historical_image, self.expected)
        self.assertEqual(report, {
            "pages": [30, 53, 89, 118], "rows": 61, "reference_tokens": 420,
            "first": 76, "prior_strict": 52, "prior_best": 50,
            "prior_image_strict": 43, "prior_image_best": 43,
        })

    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=Path(__file__).parent)
        self.addCleanup(temp.cleanup)
        self.readings, self.text, self.image = [Path(temp.name) / n for n in ("reading", "text", "image")]
        for directory in (self.readings, self.text, self.image):
            directory.mkdir()
        for page in score.PAGES:
            lines = [{"line": line, "lm_text": row["first"]}
                     for (p, line), row in self.historical.items() if p == page]
            self.write_page(self.readings, page, {"page": f"p{page:03d}", "blind": True, "lines": lines})
            for directory in (self.text, self.image):
                self.write_page(directory, page, {"page": page, "rows": {}})

    @staticmethod
    def page_path(directory, page):
        return directory / f"p{page:03d}.json"

    def write_page(self, directory, page, content):
        self.page_path(directory, page).write_text(json.dumps(content), encoding="utf-8")

    def test_sparse_answers_keep_the_full_denominator(self):
        (self.text / "unrelated.json").write_text("invalid", encoding="utf-8")
        report = score.evaluate(self.readings, self.text)
        summary = report["overall"]
        self.assertEqual(len(report["rows"]), 61)
        self.assertEqual(summary["reference_tokens"], 420)
        self.assertEqual(summary["text_answered"], 0)
        self.assertEqual(summary["stages"]["strict"]["word_errors"]["total"], 76)
        comparison = summary["comparisons"]["strict_vs_first"]
        self.assertEqual((comparison["wins"], comparison["losses"], comparison["ties"]), (0, 0, 61))
        self.assertEqual(summary["stages"]["prior_strict"]["word_errors"]["total"], 52)
        self.assertEqual(sum(p["rows"] for p in report["per_page"].values()), 61)

    def test_image_changes_and_fallbacks_are_paired_by_address(self):
        errors = [(key, row) for key, row in self.historical.items() if row["ref"] != row["first"]]
        ((p1, r1), first_row), ((p2, r2), second_row) = errors[:2]
        text_rows = {str(r1): {"strict": first_row["ref"], "best": first_row["first"], "changes": []}}
        self.write_page(self.text, p1, {"page": p1, "rows": text_rows})
        image_rows = {str(r2): {"final": second_row["ref"], "checks": []}}
        self.write_page(self.image, p2, {"page": p2, "rows": image_rows})
        report = score.evaluate(self.readings, self.text, self.image)
        rows = {(row["page"], row["row"]): row for row in report["rows"]}
        self.assertEqual(rows[p1, r1]["comparisons"]["strict_vs_first"]["result"], "win")
        self.assertEqual(rows[p1, r1]["stages"]["image_strict"]["word_errors"]["total"], 0)
        self.assertGreater(rows[p1, r1]["stages"]["image_best"]["word_errors"]["total"], 0)
        self.assertEqual(rows[p2, r2]["comparisons"]["image_strict_vs_strict"]["result"], "win")
        self.assertEqual(rows[p2, r2]["stages"]["image_best"]["word_errors"]["total"], 0)
        self.assertEqual(report["overall"]["image_answered"], 1)

    def test_missing_page_and_mismatched_first_fail(self):
        self.page_path(self.text, 118).unlink()
        with self.assertRaises(FileNotFoundError):
            score.evaluate(self.readings, self.text)
        self.write_page(self.text, 118, {"page": 118, "rows": {}})
        initial = json.loads(self.page_path(self.readings, 118).read_text(encoding="utf-8"))
        initial["lines"][0]["lm_text"] = "changed"
        self.write_page(self.readings, 118, initial)
        with self.assertRaisesRegex(ValueError, "first reading differs"):
            score.evaluate(self.readings, self.text)

    def test_invalid_page_row_and_answer_fail(self):
        with self.subTest("page"):
            self.write_page(self.image, 30, {"page": 53, "rows": {}})
            with self.assertRaisesRegex(ValueError, "mismatched page header"):
                score.evaluate(self.readings, self.text, self.image)
        with self.subTest("row"):
            self.write_page(self.text, 30, {
                "page": 30, "rows": {"999": {"strict": "a", "best": "a", "changes": []}}
            })
            with self.assertRaisesRegex(ValueError, "has no initial reading"):
                score.evaluate(self.readings, self.text)
        with self.subTest("answer"):
            line = next(r for p, r in self.historical if p == 30)
            self.write_page(self.text, 30, {"page": 30, "rows": {str(line): {"strict": "a", "changes": []}}})
            with self.assertRaisesRegex(ValueError, "missing or blank best"):
                score.evaluate(self.readings, self.text)
        with self.subTest("duplicate"):
            self.page_path(self.text, 30).write_text('{"page": 30, "rows": {}, "rows": {}}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                score.evaluate(self.readings, self.text)


if __name__ == "__main__":
    unittest.main()
