"""Verify the design and replay decisions from squared feature distances."""

import sys
import unittest
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np

import cut190 as cut

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "189-source"))
import test189 as check

m = cut.m


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = m.inv.loc.inputs()
        cls.boxes, cls.cuts, cls.one, cls.twos = data
        cls.rows = {
            (alt, split): m.experiment(*data, alt, split)
            for alt, split in product((False, True), (0, "parts"))
        }
        cls.extra = tuple(
            i for i, b in enumerate(cls.boxes) if b.page == 93 and b.label == "12"
        )
        cls.refs = {
            key: {"1": check.features(cls.one), "2": check.features(two)}
            for key, two in cls.twos.items()
        }

    def test_design(self):
        seen = set()
        self.assertEqual(len(self.extra), 2)
        for alt in (False, True):
            rows = self.rows[alt, 0]
            originals = {
                r.trial.page: set(r.trial.source) for r in rows if r.trial.slot is None
            }
            expected = (
                {83: [171, 396, 652], 86: [368, 588, 349]}
                if alt
                else {83: [1286, 1491, 1771], 86: [334, 605, 918]}
            )
            available = {}
            for p, ids in originals.items():
                self.assertCountEqual(
                    [self.boxes[i].bounds[0] for i in ids], expected[p]
                )
                available[p] = {
                    i
                    for i, b in enumerate(self.boxes)
                    if b.page == p and b.label in ("11", "12", "21", "22")
                } - ids
            self.assertEqual(
                Counter(r.group for r in rows),
                {"original": 2, "control": 12, "missing": 15, "duplicate": 9, "22": 9},
            )
            for r in rows:
                t = r.trial
                key = frozenset(t.source)
                self.assertNotIn(key, seen)
                seen.add(key)
                self.assertCountEqual(t.targets, available[{83: 86, 86: 83}[t.page]])
                if t.donor is not None:
                    self.assertIn(t.donor, available[t.page])
                    self.assertEqual(key, (originals[t.page] - {t.slot}) | {t.donor})
                labels = [self.boxes[i].label for i in t.source]
                absent = [k for k in (0, 1) if all(x[k] == "1" for x in labels)]
                self.assertEqual(absent, [] if r.missing is None else [r.missing])
        self.assertEqual(len(seen), 94)

    def test_replay(self):
        for (_, split), rows in self.rows.items():
            bank = [[check.features(x) for x in p.get(split, p[0])] for p in self.cuts]
            for r in rows:
                t = r.trial._replace(targets=r.trial.targets + self.extra)
                names = check.assign(t.source, bank, self.refs[m.FIXED])
                self.assertEqual(names, r.choice.names)
                halves = [
                    bank[t.source[names.index(n)]][k]
                    for k, n in enumerate(("21", "12"))
                ]
                for key, ref in self.refs.items():
                    margins = [
                        (
                            check.distance(a, ref["1"]) - check.distance(a, ref["2"])
                        ).mean()
                        for a in halves
                    ]
                    np.testing.assert_allclose(
                        margins, r.choice.margins[key], atol=1e-12, rtol=0
                    )
                    self.assertGreater(abs(margins[0] - margins[1]), 1e-10)
                    self.assertEqual(np.argmin(margins), r.choice.sides[key])
                raw, twos, both = [
                    np.array(check.predict(t, bank, names, s)) for s in ("", "2", "12")
                ]
                weak = r.choice.sides[m.FIXED]
                left = np.column_stack([twos[:, 0], raw[:, 1]])
                right = np.column_stack([raw[:, 0], twos[:, 1]])
                calls = np.stack(
                    [
                        raw,
                        left,
                        right,
                        (left, right)[weak],
                        (right, left)[weak],
                        twos,
                        both,
                    ]
                )
                truth = [[int(d) - 1 for d in self.boxes[i].label] for i in t.targets]
                np.testing.assert_array_equal(
                    (calls == truth).all(2), np.hstack((r.pairs, r.extra))
                )

    def test_isolation(self):
        for r in self.rows[True, 0]:
            ids = r.trial.source[::-1]
            result = m.choose(
                {i: self.cuts[i] for i in ids}, ids, self.one, self.twos, 0
            )
            self.assertEqual(r.choice.names[::-1], result.names)
            self.assertEqual(r.choice.sides, result.sides)
        self.assertIsNone(m.weaker([0.0, 1e-10]))
        self.assertEqual(m.weaker([0.0, 2e-10]), 0)
        self.assertEqual(m.weaker([0.2, -0.3]), 1)

    def test_common_examples(self):
        rows = [r for r in self.rows[True, 0] if r.trial.page == 86 and r.missing == 0]
        shared = set.intersection(*(set(r.trial.source) for r in rows))
        self.assertEqual(len(rows), 6)
        self.assertEqual({self.boxes[i].bounds[0] for i in shared}, {368, 588})
        truth = self.refs[m.FIXED]
        for i in shared:
            k = {368: 0, 588: 1}[self.boxes[i].bounds[0]]
            updated = cut.change(self.cuts, [i], (k,))
            a = check.features(self.cuts[i]["parts"][k])
            value = (
                check.distance(a, truth["1"]) - check.distance(a, truth["2"])
            ).mean()
            cases = [r.trial for r in rows]
            result = cut.diagnose(
                self.boxes, self.cuts, self.one, self.twos, cases, updated, "M"
            )
            for r, (choice, hits) in zip(rows, result, strict=True):
                margins = list(r.choice.margins[m.FIXED])
                if r.choice.names[r.trial.source.index(i)][k] == "2":
                    margins[k] = value
                np.testing.assert_allclose(
                    margins, choice.margins[m.FIXED], atol=1e-12, rtol=0
                )
                self.assertEqual(choice.names, r.choice.names)
                self.assertEqual(choice.sides[m.FIXED], 0)
                np.testing.assert_array_equal(hits, r.pairs[m.METHODS.index("left")])

    def test_diagnosis(self):
        for split in (0, "parts"):
            rows = [r for r in self.rows[True, split] if r.trial.page == 86]
            modified = (
                self.cuts
                if split == 0
                else cut.change(self.cuts, range(len(self.cuts)))
            )
            outcomes = cut.diagnose(
                self.boxes,
                self.cuts,
                self.one,
                self.twos,
                [r.trial for r in rows],
                modified,
            )
            for (choice, hits), r in zip(outcomes, rows, strict=True):
                self.assertEqual(choice, r.choice)
                np.testing.assert_array_equal(hits, r.pairs[m.METHODS.index("weak")])


if __name__ == "__main__":
    unittest.main()
