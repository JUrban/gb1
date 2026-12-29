"""Check isolation, group independence, decisions and measurements on real photos."""

import unittest
from unittest.mock import patch

import numpy as np

from contrast135 import decode, partition
from line135 import measure
from score135 import logic132, metrics, readings

# isort: split
from joint133 import Proof


class ProofTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (
            cls.slots,
            cls.skeleton,
            cls.photos,
            cls.proofs,
            cls.groups,
            cls.kinds,
            cls.peak,
            cls.cuts,
            cls.pred,
            cls.y,
        ) = readings()

    def test_higher_order(self):
        # Pair relationships are insufficient for a three-way parity constraint.
        parity = Proof(
            ("a",), np.arange(3), np.array([[0, 0, 0], [0, 1, 1], [1, 0, 1], [1, 1, 0]])
        )
        with self.assertRaisesRegex(ValueError, "higher order"):
            partition([parity], np.array(["p"] * 3))

    def test_label_isolation(self):
        coords, labels, key = logic132.read()
        other = {k: f.swapcase() if len(f) == 3 else f for k, f in labels.items()}
        with patch.object(logic132, "read", return_value=(coords, other, key)):
            *_, cuts, pred, y = readings()
        np.testing.assert_array_equal(y, 1 - self.y)
        self.assertEqual(cuts, self.cuts)
        for method in ("few", "independent", "local", "away", "repeat"):
            np.testing.assert_array_equal(self.pred[method], pred[method])

    def test_proof_isolation(self):
        for p in self.proofs:
            corrupted = self.peak.copy()
            corrupted[p.idx] = 10000000
            k = p.nodes[0]
            for mode in self.cuts:
                self.assertEqual(
                    decode(self.groups, corrupted, mode)[2][k], self.cuts[mode][k]
                )
            for name, v in self.pred.items():
                if name != "independent":
                    self.assertTrue((p.options == v[p.idx]).all(axis=1).any())
        tied = decode(self.groups, np.ones(len(self.y), dtype=int))[0]
        for p in self.proofs:
            np.testing.assert_array_equal(tied[p.idx], p.options[0])

    def test_forecast(self):
        expected = {
            "independent": (74, 27, 2),
            "few": (86, 35, 12),
            "local": (93, 37, 11),
            "repeat": (76, 24, 6),
            "away": (82, 28, 7),
            "trained": (107, 50, 17),
            "targeted": (97, 41, 13),
        }
        for k, v in self.pred.items():
            result = metrics(v, self.y, self.proofs, np.ones(len(v), dtype=bool))
            self.assertEqual(
                (result["terms"], result["expressions"], result["proofs"]), expected[k]
            )
        self.assertEqual(sum(self.kinds == "contrast"), 36)
        before, after = self.pred["trained"], self.pred["targeted"]
        changed = before != after
        self.assertEqual(changed.sum(), 10)
        self.assertFalse((after[changed] == self.y[changed]).any())

    def test_lines(self):
        linked, after, raw = measure(self.slots, self.skeleton, self.peak)
        self.assertEqual(linked, set(logic132.read()[2]))
        self.assertEqual((decode(self.groups, raw)[0] == self.y).sum(), 94)
        for shift, v in after.items():
            result = decode(self.groups, v)[0]
            for i, (k, _) in enumerate(self.slots):
                if k not in linked:
                    self.assertEqual(v[i], self.peak[i])
            self.assertEqual((result == self.y).sum(), {0: 93, -8: 91, 8: 98}[shift])
            for g in self.groups:
                if g.kind == "contrast" and g.proof == "50.05a":
                    self.assertEqual(
                        bool((result[g.indices] == self.y[g.indices]).all()), shift == 0
                    )


if __name__ == "__main__":
    unittest.main()
