"""Local tests, including a synthetic check of both worker interfaces."""

import json
import unittest
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from audit66 import sources, trials, worker
from ink66 import recover, role, separate
from inverse66 import (
    analyze,
    answers,
    evaluate,
    inverse,
    logic,
    select,
    sl,
    symbols,
    tables,
)

AXIOM = r"$A \to (B \to A)$"
DAMAGE = r"$B \to (B \to A)$"


class TestRepair(unittest.TestCase):
    def test_small(self):
        self.assertTrue(tables(logic.parse("(A & B) -> A")))
        self.assertFalse(tables(logic.parse("(A <-> B) | ~A")))
        self.assertEqual(sum(w for _, _, _, w in trials(AXIOM)), 1)
        self.assertEqual(inverse(AXIOM), ())

    def test_question(self):
        options = inverse(DAMAGE)
        self.assertEqual(len(options), 4)
        self.assertEqual(select(options), 1)
        self.assertEqual(
            {k: len(v) for k, v in answers(options, 1).items()},
            {"A": 1, "add bar": 1, "unchanged": 2},
        )
        q = evaluate(DAMAGE, AXIOM, "letter")
        self.assertEqual(
            (q["unique_tree"], q["query"], q["random_site"]), (0, 1, Fraction(1, 2))
        )
        self.assertFalse(evaluate(DAMAGE, r"$B \to (A \to A)$", "letter")["query"])

    def test_alias(self):
        seq = AXIOM.replace(r"\to", r"\seq", 1)
        self.assertEqual(analyze(AXIOM), analyze(seq))
        self.assertNotEqual(symbols(AXIOM), symbols(seq))
        self.assertEqual(len(answers(inverse(r"$A \lor (B \to A)$"), 2)["→"]), 1)

    def test_role(self):
        tex = r"$(A \seq B) \seq ((B \seq A) \seq (A \sim C))$"
        self.assertEqual(
            recover(tex),
            {
                "replant": {9: ["C"]},
                "broader": {9: ["C"], 10: ["A", "B"]},
                "inspect": 10,
            },
        )
        self.assertEqual(role()["AA"], role()["AB"])
        self.assertEqual(role()["AC"], [])
        self.assertEqual([k for k, v in separate().items() if v], ["AB"])

    def test_counts(self):
        sample = {
            "page": "p022",
            "kind": "letter",
            "layer": "T",
            "token": "r03.1",
            "original": AXIOM,
            "planted": DAMAGE,
            "result": "restored",
        }
        out = worker([sample])
        self.assertEqual(out["groups"]["ambiguous"]["restored"], 1)
        self.assertNotIn("p022", json.dumps(out))
        self.assertNotIn("r03.1", json.dumps(out))
        with self.assertRaises(ValueError):
            worker([dict(sample, page="p025")])

    def test_resultscore(self):
        # A reader using OR_FIRST must retain its bracketing for H43.
        tex = next(t for a, _, t in sources() if a == (14, 5, 1))
        lg = sl._logic()
        lg.OR_FIRST = True
        raw = lg.from_tex(tex)
        explicit = lg.show(lg.parse(raw))
        self.assertEqual(logic.parse(explicit), lg.parse(raw))
        with TemporaryDirectory() as dest, redirect_stdout(StringIO()):
            for text, expected in ((raw, "not an identity"), (explicit, "an identity")):
                path = Path(dest)
                row = [
                    "R001",
                    "c00",
                    "14",
                    "test",
                    "test",
                    text,
                    "proved on the page",
                    "-",
                    "-",
                ]
                (path / "results.tsv").write_text("\t".join(row) + "\n")
                sl.cmd_resultscore(SimpleNamespace(dest=dest))
                counts = json.loads((path / "resultscore.json").read_text())
                self.assertEqual(counts[f"propositional and proved: {expected}"], 1)
