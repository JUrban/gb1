"""Proof corruption, model scope, independent finite checks and reading controls."""

import json
import unittest
from itertools import product
from pathlib import Path

import proofs64 as p


class Checks(unittest.TestCase):
    def test_mutated_proof(self):
        derivation = p.derive_k()
        derivation.f[0] = p.J["J∨"]
        derivation.steps[0] = ("J∨", ({},))
        with self.assertRaises(AssertionError):
            p.replay(derivation, p.K, {"J∨", "II.1", "I.4"})

    def test_missing_principle(self):
        with self.assertRaises(AssertionError):
            p.replay(p.derive_ii(), p.common(p.X, p.A, p.B), {"J&", "I.3", "I.4"})
        self.assertEqual(len(p.certificates()), 6)

    def test_scope(self):
        models = p.matrices()
        expected = {
            "ordinary": set(),
            "no pairing": {"J&", "II.3"},
            "no weakening": {"I.1", "J&", "II.3", "∨3"},
            "no weakening through V with R": {"I.1", "J&", "D"},
            "page 29 scale": {"I.2"},
            "no contraction": {"I.2", "II.3"},
        }
        for key, fails in expected.items():
            self.assertEqual(set(models[key]["fails"]), fails)
            self.assertIn("J∨", models[key]["valid"])

    def test_detachment(self):
        with self.assertRaises(AssertionError):
            p.inspect([0, 1], {1}, lambda a, b: 1, min)

    def test_boolean(self):
        # Test against independent pointwise order conditions.
        passed = p.tables()
        for s in passed["none"]:
            f = [int(v) for v in s]
            self.assertEqual(s in passed["28.03"], bool(f[-1]))
            self.assertEqual(s in passed["28.18"], all(f[1:]))
            self.assertEqual(s in passed["28.19"], not f[0])
            self.assertIn(s, passed["28.20"])
        self.assertEqual(passed["○1+○2+○3"], ["0111"])
        self.assertEqual(passed["○1+○2"], passed["28.18"])
        self.assertEqual(passed["○3"], passed["28.19"])
        self.assertEqual(passed["○1+○3"], ["0011", "0111"])
        self.assertEqual(passed["○2+○3"], ["0101", "0111"])

    def test_meets(self):
        # Brute force all tables on the original p.29 scale in half units.
        # Index them back in increasing truth order only at serialization.
        d = range(3)
        pairs = list(product(d, repeat=2))

        def arrow(x, y):
            return max(y - x, 0)

        out = {"projections": 0, "J&": [], "II.3": []}
        for bits in product(d, repeat=9):
            if any(
                arrow(v, a) or arrow(v, b)
                for (a, b), v in zip(pairs, bits, strict=True)
            ):
                continue
            out["projections"] += 1
            code = "".join(str(2 - x) for x in reversed(bits))
            if all(
                arrow(a, arrow(b, v)) == 0
                for (a, b), v in zip(pairs, bits, strict=True)
            ):
                out["J&"].append(code)
            if all(
                arrow(arrow(x, a), arrow(arrow(x, b), arrow(x, v))) == 0
                for (a, b), v in zip(pairs, bits, strict=True)
                for x in d
            ):
                out["II.3"].append(code)
        for key in ("J&", "II.3"):
            out[key].sort()
        self.assertEqual(out, p.possible_meets())

    def test_recorded_shapes(self):
        records = json.loads(Path(__file__).with_name("signs.json").read_text())
        self.assertEqual(set(records), {"0.35", "0.5", "0.65"})
        for run in records.values():
            choices = run["binary"]
            self.assertEqual(choices["28.03"]["with circles"]["choice"], "&")
            controls = [(k, r) for k, r in choices.items() if k.endswith(("v", "a"))]
            self.assertEqual(len(controls), 10)
            for key, row in controls:
                self.assertNotEqual(key, row["nearest"])
                self.assertEqual(row["choice"], "&" if key.endswith("a") else "∨")
            self.assertEqual(run["two clusters"]["partitions"], 31)
            self.assertEqual(run["proof roles"]["partitions"], 1)
            for k in ("two clusters", "proof roles"):
                self.assertEqual(run[k]["sequence"], "∨○○∨○∨")
            for extra, row in run["transfer"].items():
                self.assertEqual(
                    row["sequence"], "∨○○∨○∨" if extra != "none" else "∨&∨∨&∨"
                )
                self.assertTrue(
                    all(k[:2] == "22" or k in extra.split(",") for k in row["nearest"])
                )


if __name__ == "__main__":
    unittest.main()
