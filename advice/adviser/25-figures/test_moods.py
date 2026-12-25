import json
import unittest
from itertools import product
from pathlib import Path

from corrupt import experiment
from moods import (
    FIGURES,
    TABLES,
    TERM,
    candidates,
    counterexamples,
    holds,
    outcome,
    valid,
)


class Check(unittest.TestCase):
    def test_cells(self):
        for world in range(1, 256):
            atoms = {i for i in range(8) if (1 << i) & world}
            classes = {
                t: {i for i in atoms if i & (1 << k)} for k, t in enumerate("SMP")
            }
            for s, p in product(TERM, repeat=2):
                a, b = classes[s], classes[p]
                self.assertEqual(
                    [holds(world, ch, s + p) for ch in "AEIO"],
                    [a <= b, a.isdisjoint(b), bool(a & b), not a <= b],
                )

    def test_no_import(self):
        self.assertEqual([len(valid(f)) for f in FIGURES], [4, 4, 4, 3])
        self.assertEqual([len(valid(f, "SMP")) for f in FIGURES], [6, 6, 6, 6])
        for f, rows in TABLES.items():
            self.assertEqual(set(rows), valid(f))
        self.assertEqual(valid(4), {"AEE", "EIO", "IAI"})
        for f, w, t in [
            (3, "AAI", "M"),
            (3, "EAO", "M"),
            (4, "AAI", "P"),
            (4, "EAO", "M"),
        ]:
            self.assertIn(1, counterexamples(f, w))
            self.assertEqual([a for a in TERM if w in valid(f, a)], [t])

    def test_p49(self):
        self.assertEqual(candidates(FIGURES, "A?O", []), {"AOO"})
        self.assertEqual(candidates([2], "A??", []), {"AEE", "AOO"})
        self.assertEqual(
            candidates(FIGURES, "???", ["AEE", "EAE", "EIO"], distinct=True), {"AOO"}
        )
        self.assertEqual(
            candidates(
                FIGURES, "???", ["AEE", "EAE", "EIO"], required="SMP", distinct=True
            ),
            {"AOO", "AEO", "EAO"},
        )

    def test_noise(self):
        for mode, wrong in zip(("isolated", "given", "table"), (112, 48, 0)):
            self.assertEqual(
                experiment(mode),
                {"contradiction": 216 - wrong, "silent_error": wrong, "ambiguous": 0},
            )

    def test_results(self):
        saved = json.loads(Path(__file__).with_name("results.json").read_text())
        self.assertEqual(json.loads(json.dumps(outcome())), saved)
        self.assertEqual(saved["score"]["none_unknown_True_3"]["forced"], 12)
        self.assertEqual(saved["score"]["SMP_given_True_1"]["forced"], 24)


if __name__ == "__main__":
    unittest.main()
