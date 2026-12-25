"""Small, image-free checks of fold boundaries, donor changes and formula constraints."""

import json
import unittest
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from signs47 import FOCUS, OUT, ROOT, distinct, gallery, unanimous
from steps47 import BOOL, CLAUSES, application, clause, complement, expansion, op
from withhold47 import compare, predict, trim


class Signs(unittest.TestCase):
    def test_distinct(self):
        keys = [(1, 1), (1, 2), (2, 2), (3, 2), (4, 1)]
        self.assertEqual(distinct([0, 1, 2, 3, 4], keys), [0, 2, 3])
        self.assertEqual(distinct([1, 0, 2, 4], keys), [1, 2, 4])
        self.assertEqual(distinct([0, 1], keys), [0])

    def test_all_views_required(self):
        yes = ["also"] * 3
        self.assertEqual(unanimous([yes] * 3), "also")
        for no in ([], yes[:2], ["auch"] * 3, ["also", "also", "sowie"]):
            self.assertIsNone(unanimous([yes, yes, no]))
        self.assertIsNone(unanimous([yes] * 2))

    def test_pruned_matches_full(self):
        keys = [(1, 0), (1, 1), (2, 0), (3, 0), (4, 0), (5, 0)]
        for order in permutations(range(6)):
            cut = trim(np.array(order), keys, {0, 1, 2})
            for drop in [(), (0,), (1,), (0, 1), (1, 2), (0, 1, 2)]:
                small = distinct([k for k in cut if k not in drop], keys)
                full = list(dict.fromkeys(keys[k][0] for k in order if k not in drop))[
                    :3
                ]
                self.assertEqual(
                    small,
                    [
                        next(k for k in order if k not in drop and keys[k][0] == p)
                        for p in full
                    ],
                )

    def test_donor_only(self):
        keys = [(10, 8, 0), (1, 1, 1), (2, 1, 1), (3, 1, 1), (4, 1, 1)]
        labels = ["sowie"] + ["also"] * 4
        votes = [[0, 1, 2, 3]] * 3
        self.assertIsNone(predict(votes, keys, labels))
        self.assertEqual(predict(votes, keys, labels, [0]), "also")
        report = compare(keys, labels, [None] * 5, ["also"] * 5, [1])
        self.assertEqual(report["all"]["n"], 3)
        self.assertEqual(report["also"]["after"]["agree"], 3)

    def test_reject_reserved(self):
        with TemporaryDirectory() as folder:
            base = Path(folder) / "base.npz"
            extras = Path(folder) / "extra.npz"
            np.savez(base, keys=[(25, 0, 0)])
            np.savez(extras, keys=[(25, 0, 0)])
            with self.assertRaisesRegex(ValueError, "wrong gallery"):
                gallery(base, extras)

    def test_all_recorded_donors(self):
        d = Path(__file__).parent
        folds = {
            p: r["fold"]
            for r in json.loads((ROOT / "config/folds.json").read_text())["folds"]
            for p in r["pages"]
        }
        for name in ["signs", "third"]:
            v = json.loads((d / (name + ".json")).read_text())
            for q, row in v.get("cases", v).items():
                p = int(q.split(".")[0])
                self.assertNotIn(p, OUT)
                for mode in ("original", "complete", "remove"):
                    for group in (
                        "best_three_pages",
                        "also",
                        "top",
                        "without_other_query",
                        "available_sowie",
                    ):
                        for tag, _, _ in row[mode].get(group, []):
                            donor = int(tag.split(".")[0])
                            self.assertNotIn(donor, OUT)
                            self.assertNotEqual(folds[p], folds[donor])
        self.assertEqual(len(FOCUS), 3)


class Steps(unittest.TestCase):
    def test_truth_tables(self):
        self.assertTrue(application()["identity"])
        self.assertEqual(
            [
                sum(not clause(c, a, b) for a, b in product(BOOL, repeat=2))
                for c in CLAUSES
            ],
            [1] * 4,
        )
        with self.assertRaises(ValueError):
            op("?", True, False)

    def test_connectives(self):
        r = expansion()
        self.assertCountEqual(r["equivalent"], [["∨", "∧"], ["∧", "∨"]])
        self.assertEqual(r["one_distribution"], [["∨", "∧"]])
        self.assertEqual(r["and_binds_tighter_failures_ABC"], [[1, 0, 0]])

    def test_orders(self):
        # Each clause excludes one assignment. Keep only (A,B)=(1,0).
        good = [c for c in CLAUSES if clause(c, True, False)]
        r = complement()
        self.assertEqual(r["equivalent"], len(list(permutations(good))))
        self.assertCountEqual(
            r["contract_first_pair"],
            [p for p in permutations(good) if p[-1] == "¬A∨¬B"],
        )
        self.assertEqual(r["first_B_unbarred"], [("A∨B", "A∨¬B", "¬A∨¬B")])


if __name__ == "__main__":
    unittest.main()
