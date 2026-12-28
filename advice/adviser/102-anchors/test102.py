"""Synthetic cases for spans and guards on the aggregate-only replay."""

import json
import unittest
from collections import Counter

import cv2
import numpy as np

import scan102 as scan
import spans102 as s


def point(x, y=30):
    return (x, y, x, y)


def line(xs):
    return [(i + 1, "", [point(x)], point(x + 2)) for i, x in enumerate(xs)]


class SpanTest(unittest.TestCase):
    def test_windows(self):
        xs = line((100, 160, 220, 280))
        cases = list(s.windows(xs, 0))
        self.assertEqual(
            Counter(t for t, _, _ in cases),
            dict(same=3, first_only=3, shift_one=2, disjoint=1),
        )
        self.assertEqual(cases[0], ("same", (100, 30, 160, 30), (102, 30, 162, 30)))
        self.assertEqual(cases[3], ("disjoint", (100, 30, 160, 30), (222, 30, 282, 30)))
        self.assertEqual(len(list(s.windows([xs[0], xs[2]], 0))), 0)
        self.assertFalse(list(s.windows(line((5, 3)), 0)))
        self.assertEqual(s.span((point(1, 5), point(2, 9))), (1, 7, 2, 7))

    def test_one_anchor_is_insufficient(self):
        a, b = (10, 20, 75, 20), (75, 20, 139, 20)
        self.assertTrue(s.compare(a, b, None)["current"])
        for other in (b, point(10), point(75)):
            self.assertEqual(s.compare(a, other, None)["strict"], 0)
        self.assertEqual(s.compare(a, point(10), None)["one_end"], 1)
        self.assertEqual(s.compare(a, point(10), None), s.compare(point(10), a, None))
        self.assertEqual(s.compare(None, b, None), Counter(n=1, missing=1))
        with self.assertRaises(ValueError):
            s.ends((12, 2, 18, 3))

    def test_bounds_and_ink(self):
        labels = np.zeros((100, 250), np.int32)
        labels[30, 8:140] = 1
        mask = (labels, None)
        a = (10, 30, 100, 30)
        b = (47, 30, 102, 30)
        self.assertEqual(s.compare(a, b, mask)["strict"], 0)
        self.assertEqual(s.compare(a, b, mask)["rescue"], 1)
        self.assertEqual(s.compare(a, (61, 30, 102, 30), mask)["rescue"], 0)
        self.assertEqual(s.compare(point(10), point(47), mask)["rescue"], 0)
        self.assertTrue(s.near(point(10, 20), point(35, 55)))
        self.assertFalse(s.near(point(10, 20), point(35, 56)))
        labels[30, 40:] = 2
        self.assertEqual(s.compare(a, b, mask)["rescue"], 0)
        labels.fill(0)
        self.assertEqual(s.compare(a, b, mask)["rescue"], 0)

    def test_midpoint_rule(self):
        normal = (0, 30, 100, 30)
        wider = (40, 30, 140, 30)
        inside = (10, 30, 30, 30)
        self.assertTrue(s.mutual(normal, wider))
        self.assertFalse(s.mutual(normal, inside))
        self.assertFalse(s.mutual(normal, point(50)))
        self.assertFalse(s.mutual(normal, (0, 66, 100, 66)))
        self.assertTrue(s.compare(normal, wider, None)["midpoint"])
        self.assertFalse(s.compare(normal, wider, None)["strict"])

    def test_reports(self):
        scan.verify(scan.H90)
        scan.verify(scan.H91)
        records = list(scan.packet_rows())
        self.assertEqual(len(records), 42)
        self.assertEqual(len({r["photo side"] for r, _, _ in records}), 30)
        for _, _, (a, b) in records:
            self.assertTrue(a is not None and b is not None)
            r = s.compare(a, b, None)
            self.assertEqual(r, s.compare(b, a, None))
            self.assertLessEqual(r["strict"], r["current"])

    def test_recount_from_rulers_without_ink(self):
        data = json.loads((s.HERE / "counts.json").read_text())
        counts = {name: Counter() for name in ("real", "formula", "empty")}
        for r, _, (a, b) in scan.packet_rows():
            k = {"asked": "real", scan.EMPTY: "empty", scan.FORMULA: "formula"}[
                r["kind"]
            ]
            dx = max(abs(a[0] - b[0]), abs(a[2] - b[2]))
            dy = abs(a[1] - b[1])
            strict = dx <= 25 and dy <= 35
            widths = [z[2] - z[0] for z in (a, b)]
            delta = abs((a[0] + a[2]) - (b[0] + b[2]))
            matching_centres = 0 < min(widths) and delta <= min(widths) and dy <= 35
            current = (
                strict
                if max(widths) == 0
                else max(a[0], b[0]) - min(a[2], b[2]) <= 80 and dy <= 80
            )
            counts[k].update(
                n=1,
                strict=int(strict),
                midpoint=int(strict or matching_centres),
                current=int(current),
            )
        for k, counts_here in counts.items():
            target = data["photos"][k]
            self.assertEqual(target["ink_only"], 0)
            self.assertEqual(counts_here, {j: target[j] for j in counts_here})

    def test_hand_and_totals(self):
        cv2.setNumThreads(1)
        data = json.loads((s.HERE / "counts.json").read_text())
        self.assertEqual(s.benchmark(), data["hand"])
        actual = data["photos"]["real"]
        for stage in ("H90/", "H91/"):
            grouped = Counter()
            for k, t in data["by_decision"].items():
                if k.startswith(stage):
                    grouped.update(t)
            self.assertEqual(grouped, actual)
        group = data["by_decision"]
        self.assertEqual(group["open_nothing"]["n"], 8)
        totals = Counter()
        for label, x in group.items():
            if label.startswith("open_nothing/"):
                totals.update(x)
        self.assertEqual(totals, group["open_nothing"])
        self.assertEqual(
            group["open_both_typed_signs"]["n"], group["open_nothing/typed+typed"]["n"]
        )
        self.assertEqual(data["earlier"]["formula_both_correct"]["n"], 3)


if __name__ == "__main__":
    unittest.main()
