"""Regression tests without books. Run separately from production tests."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from bridge76 import candidates, countercheck
from compare76 import actual, analyze, frozen, readers
from copies76 import check
from pm76 import display, fingerprint, skeleton


class Test76(unittest.TestCase):
    def test_renaming(self):
        first = r"$(A_1 \& A_2) \to A_1$"
        second = r"$(A_1 \& A_2) \to A_2$"
        one, two = (fingerprint(analyze(t)[0]) for t in (first, second))
        self.assertNotEqual(one, two)
        self.assertEqual(skeleton(one), skeleton(two))
        self.assertEqual(one, display(r"\(\vdash : p.q.\supset.p \quad [test]\)"))
        self.assertEqual(two, display(r"\(\vdash : p.q.\supset.q\)"))
        self.assertIsNone(display(r"\(p.q=...\)"))
        with self.assertRaises(ValueError):
            display(r"\(\vdash \exists x\)")

    def test_scope_warning(self):
        a = analyze(r"$A \to (B \to A)$")[0]
        b = analyze(r"$(A \to B) \to A$")[0]
        self.assertNotEqual(a, b)
        self.assertEqual(fingerprint(a), fingerprint(b))

    def test_countercheck(self):
        x = candidates(r"$A \seq (B \seq A \lor B)$")
        y = candidates(r"$A \lor (B \seq A\& B)$")
        self.assertEqual((len(x), len(y), len(x & y)), (13, 7, 2))
        self.assertEqual(
            sorted(countercheck(t)["falsifying_II3"] for t in x & y), [[], ["0000"]]
        )

    def test_copies(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp)
            page = f / "units/c01/page001"
            page.mkdir(parents=True)
            (page / "text.md").write_text(
                "r00 | – | (not text)\nr01 | T | 1:gut   2:hier\n"
            )
            (f / "tools").mkdir()
            t = f / "tools/lecture_rows.tsv"
            t.write_text("c01\t1\tr01\tT\t1:gut 2:hier\n")
            self.assertEqual(check(f)["disagreements"], 0)
            t.write_text("c01\t1\tr01\tT\t1:anders 2:hier\n")
            self.assertEqual(check(f)["disagreements"], 1)
            t.write_text("c01\t1\tr02\tT\t1:anders 2:hier\n")
            self.assertEqual(check(f)["disagreements"], 2)
            t.write_text("c01\t25\tr01\tT\t1:fixture\n")
            with self.assertRaises(ValueError):
                check(f)

    def test_baseline(self):
        text, layer, items, _ = frozen()
        report = actual(text, layer, items, {}, set(), *readers(text, items))
        old = json.loads((HERE.parent / "67-formulas/counts.json").read_text())["H41"][
            "by"
        ]["all"]
        new = report["by"]["all"]
        for key, baseline in [("uniform", "guess"), ("local", "local"), ("mass", "n")]:
            self.assertAlmostEqual(new[key], old[baseline], delta=0.00001)
        self.assertEqual(new["local_then_book"], new["local"])
        self.assertEqual(new["book"], new["uniform"])


if __name__ == "__main__":
    unittest.main()
