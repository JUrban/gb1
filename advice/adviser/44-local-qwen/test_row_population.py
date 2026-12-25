"""Exhaustive short tokens plus complete mock first-pass rows."""
from itertools import product
import unittest
from unittest.mock import patch

from row_population import table, kind
from correct import page_file
from qwen_text import text_groups
from edition import machine

CAL = {"method": "isotonic", "x": [1], "y": [.75]}


def line(t):
    return dict(line=0, greedy=t, lm_text=t, nbest=[dict(text=t, score=1)] if t else [])


class Populations(unittest.TestCase):
    def test_cells(self):
        rows = [line(t) for t in ("a", "¤", "", "7", "¤ .", "¤.", "(¤)", "¤¤", "-", "¤. 2", "ß")]
        c = table(rows)
        self.assertEqual(c["proposals"], 11)
        self.assertEqual(c["targets"], 1)
        self.assertEqual(c["context_formula_punctuation"], 2)
        self.assertEqual(c["context_multiple_formulas"], 1)
        self.assertEqual(c["context_other"], 2)
        self.assertEqual(c["context_mixed"], 1)
        self.assertEqual(c["eligible_rows"], 8)
        self.assertEqual(c["eligible_tokens"], 9)
        self.assertEqual(c["fixed_tokens"], 3)

    def test_both_implementations(self):
        with patch.object(machine, "train_counts", return_value={}):
            for n in range(1, 4):
                for seq in product("aäß0-¤.,(", repeat=n):
                    t = "".join(seq)
                    r = line(t)
                    w, = machine.words_of(r, CAL)
                    self.assertEqual(w["p"] < 1, kind(t) != "fixed", t)
                    text, _, _ = page_file(dict(lines=[r], blind=True), 1)
                    self.assertEqual(bool(list(text_groups(text, "", 1))), bool(table([r])["targets"]), t)

    def test_inconsistent(self):
        for updates in (dict(corrected={"strict": "other"}), dict(lm_text="b"), dict(nbest=[])):
            with self.assertRaises(ValueError):
                table([dict(line("a"), **updates)])

    def test_notebook(self):
        from row_population import notebook
        from tempfile import TemporaryDirectory
        import json
        from pathlib import Path
        with TemporaryDirectory() as d:
            root = Path(d)
            (root/"lines").mkdir()
            (root/"readings").mkdir()
            (root/"pages.json").write_text(json.dumps([{"name": str(i)} for i in range(1, 64)]))
            for i in range(1, 64):
                (root/"lines"/f"{i}.json").write_text(json.dumps(dict(lines=[dict(line=0)])))
                (root/"readings"/f"{i}.json").write_text(json.dumps(dict(lines=[line("7" if i in (24,42) else "a")])))
            with patch("notebook_panels.geometry") as geometry:
                geometry.return_value = json.loads(Path(__file__).with_name("notebook-panels.json").read_bytes())
                result = notebook(root)
                self.assertEqual(result["all"]["eligible_context_rows"], 2)
                self.assertEqual(result["first_41"]["eligible_context_rows"], 1)
                self.assertEqual(result["alice_61"]["eligible_context_rows"], 0)
                (root/"lines/1.json").write_text('{"lines":[]}')
                with self.assertRaises(ValueError):
                    notebook(root)
