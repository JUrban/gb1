"""Synthetic fixtures only."""

import json
import runpy
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import isolate as m


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


class Conditions(unittest.TestCase):
    def test_upstream_switch(self):
        f = runpy.run_path(str(m.ROOT / "tests/test_pipeline.py"))
        f["test_no_1927_switch"]()

    def test_credits(self):
        base = {"zwei": ["general"]}
        lex = {"zwei": ["general", "b1927"], "drei": ["b1927"]}
        self.assertEqual(m.checked(base, lex, "Zwei\nDrei."), {"drei"})
        with self.assertRaisesRegex(ValueError, "1 extra"):
            m.checked(base, lex, "Zwei")
        with self.assertRaisesRegex(ValueError, "1 absent"):
            m.checked(base, lex, "zwei drei vier")

    def test_score(self):
        def row(t):
            return {"line": 0, "greedy": "abc", "w": 60, "lm_text": t}

        pairs = [(row("sie ruft"), row("sie ruhe")), (row("die tür"), row("der tür"))]
        s = m.window(["sie", "ruhe", "der", "tür"], pairs, {"ruhe"})
        self.assertEqual(
            [s[k][0] for k in ("original", "partial", "restore_rows_using_new")],
            [2, 0, 1],
        )
        pairs[0][0]["greedy"] = "abcde"
        with self.assertRaisesRegex(ValueError, "greedy"):
            m.window([], pairs, {"ruhe"})

    def test_two_runs(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            excerpt = root / "part.txt"
            excerpt.write_text("eins zwei\n", encoding="utf-8")
            key = root / "test.json"
            put(key, [{"page": p, "text": "eins " * 142} for p in m.LATER])
            mapping = m.load(m.ROOT / "annotations/ms1927/mapping.json")["pages"]
            names = [n for n, p in mapping.items() if p and p >= 12]
            for part in (False, True):
                d = root / ("new" if part else "base")
                path = str(excerpt) if part else None
                put(d / "info.json", {"with_1927": False, "part_1927": path})
                lex = {"eins": ["general"]}
                if part:
                    lex = {"eins": ["general", "b1927"], "zwei": ["b1927"]}
                put(d / "lexicon.json", lex)
                put(d / "pages.json", [{"name": n} for n in names])
                for name in names:
                    data = {
                        "page": name,
                        "model": "same",
                        "blind": True,
                        "lm": str(d),
                        "lm_with_1927": False,
                        "lm_part_1927": path,
                        "vocab_with_1927": False,
                        "vocab_part_1927": path,
                        "lines": [
                            {
                                "line": 0,
                                "w": 30,
                                "greedy": "zwei",
                                "lm_text": "zwei" if part else "eins",
                            }
                        ],
                    }
                    put(d / "readings" / (name + ".json"), data)
            base, new = root / "base", root / "new"
            added = m.audit_model(base, new, excerpt)
            args = SimpleNamespace(
                clean_lm=base,
                partial_lm=new,
                clean_run=base,
                partial_run=new,
                reference=key,
                excerpt=excerpt,
            )
            d = m.report(args, added)
            self.assertEqual(set(d), set(m.LATER))
            self.assertTrue(
                all(v["original"] == v["restore_rows_using_new"] for v in d.values())
            )
            put(
                key,
                [
                    {"page": p, "text": "eins " * (140 if p == 20 else 142)}
                    for p in m.LATER
                ],
            )
            self.assertEqual(sum(r["n"] for r in m.report(args, added).values()), 1418)
            bad = new / "readings" / (names[0] + ".json")
            put(bad, {**m.load(bad), "lm_part_1927": None})
            with self.assertRaisesRegex(ValueError, "provenance"):
                m.report(args, added)


if __name__ == "__main__":
    unittest.main()
