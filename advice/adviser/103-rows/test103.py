"""Synthetic ownership, loss and coordinate controls for the H90 replay."""

import json
import unittest
from unittest.mock import patch

import cv2
import numpy as np

import audit103 as audit
import optics103 as o


def synthetic():
    from segment import Line

    lab = np.zeros((210, 160), np.int32)
    lab[42:52, 30:70] = 1
    lab[62:72, 40:80] = 2
    lab[176:184, 130:140] = 3
    lab[36:39, 100:102] = 4
    stats = np.zeros((5, 5), np.int32)
    for label in (1, 2, 3, 4):
        ys, xs = np.nonzero(lab == label)
        stats[label] = (
            xs.min(),
            ys.min(),
            xs.max() - xs.min() + 1,
            ys.max() - ys.min() + 1,
            len(xs),
        )
    return dict(
        lab=lab,
        stats=stats,
        darkness=(lab > 0).astype(np.float32),
        scale=30,
        lines=[
            Line(30, 42, 140, 184, 60, [1, 3], []),
            Line(40, 62, 80, 72, 67, [2], []),
        ],
    )


class TestTrace(unittest.TestCase):
    def test_disk(self):
        y, x = o.disk((4, 4), 0, 0, 1)
        self.assertEqual(
            list(zip(x.tolist(), y.tolist(), strict=True)), [(0, 0), (1, 0), (0, 1)]
        )
        self.assertFalse(o.disk((10, 10), -31, 0)[0].size)
        self.assertEqual(o.nearest(synthetic(), 45, 55)[0], 1)
        self.assertEqual(o.nearest(synthetic(), 45, 60)[0], 2)
        self.assertIsNone(o.nearest(synthetic(), 101, 37)[0])

    def test_fixed_crop(self):
        seg = synthetic()
        original = seg["darkness"].copy()
        f = o.FixedStrip(seg, 0)
        low = np.nonzero(seg["lab"] == 3)
        high = np.nonzero(seg["lab"] == 1)
        self.assertEqual(f.remove(*low), o.Effect(80, 0, 0))
        self.assertEqual(f.remove(*low).stage, "vertical_crop")
        self.assertEqual(f.remove(*high), o.Effect(400, 400, 400))
        self.assertEqual(f.remove(*np.nonzero(seg["lab"] == 2)), o.Effect())
        np.testing.assert_array_equal(seg["darkness"], original)
        self.assertFalse(o.Effect(6, 6, 4).hit)
        self.assertEqual(o.Effect(6, 6, 4).stage, "horizontal_crop")

    def test_other_row_only(self):
        with patch.object(o.lines, "segment_page", return_value=synthetic()):
            page = o.Page(None)
        q = page.probe(0, 50, 65)
        self.assertTrue(q["inside"] and q["adjacent_box"])
        self.assertEqual(q["owner"], "elsewhere")
        self.assertFalse(q["hit"])
        self.assertTrue(q["disk"] and q["adjacent"])
        # Even a box that contains the point may lose it at the crop.
        low = page.probe(0, 134, 181)
        self.assertTrue(low["inside"] and low["full"])
        self.assertFalse(low["hit"] or low["disk"])
        self.assertEqual(low["stage"], "vertical_crop")

    def test_shared_anchor_and_jitter(self):
        with patch.object(o.lines, "segment_page", return_value=synthetic()):
            page = o.Page(None)
        boxes = [(50, 65, 50, 65), (55, 66, 55, 66)]
        extra = audit.check_shifts(page, 0, boxes, 0)
        self.assertEqual(extra["shifted"], 16)
        self.assertEqual(extra["same_component"], 1)
        self.assertEqual(extra["same_owner"], 1)
        self.assertGreater(extra["shift_owner_hit"], 0)
        self.assertLessEqual(extra["shift_same_component"], extra["shift_same_row"])

    def test_missing(self):
        with patch.object(o.lines, "segment_page", return_value=synthetic()):
            page = o.Page(None)
        q = page.probe(0, 110, 103)
        self.assertEqual(q["owner"], "no_component")
        self.assertFalse(q["hit"] or q["adjacent"])
        self.assertEqual(audit.points((141, 165, 161, 165), 130), [(11, 35), (31, 35)])
        self.assertEqual(audit.points((139, 164, 139, 164), 130), [(9, 34)])
        with self.assertRaises(ValueError):
            audit.points(None)

    def test_border_connection(self):
        # On the struck block the full ink map contains a connected stroke
        # touching the page edge. Check its removal independently of the counts.
        cv2.setNumThreads(1)
        page = o.Page(audit.archive.prev.camera(122))
        truth = json.loads(
            (audit.archive.prev.LOC / "truth_p122_p123.json").read_text()
        )
        missing = []
        for t in truth:
            if t["page"] != "p122":
                continue
            x, y = t["x"], t["y"]
            if not page.probe(t["row"], x, y)["hit"]:
                label, pixels, _ = o.nearest(page.raw, x, y)
                self.assertIsNotNone(label)
                self.assertFalse(np.any(page.seg["lab"][pixels]))
                missing.append(label)
        self.assertEqual(len(missing), 6)
        self.assertEqual(len(set(missing)), 1)
        x, _, w, _, area = page.raw["stats"][missing[0]]
        self.assertEqual(x + w, page.seg["lab"].shape[1])
        self.assertEqual(area, 130009)

    def test_totals(self):
        cv2.setNumThreads(1)
        data = json.loads((audit.HERE / "counts.json").read_text())
        for k, t in audit.hand().items():
            self.assertEqual(t, data[k])
        for k, v in data.items():
            self.assertLessEqual(v["sites_all_hit"], v["sites_all_disk"], k)
            self.assertLessEqual(v["hit"], v["full"], k)
            self.assertEqual(
                v["endpoints"],
                sum(n for key, n in v.items() if key.startswith("owner_")),
            )
            misses = sum(
                n
                for key, n in v.items()
                if key.startswith("miss_")
                and key not in {"miss_disk_hits", "miss_in_adjacent"}
            )
            self.assertEqual(v["endpoints"], v["hit"] + misses)
        for overall, parts in (
            ("hand", ["hand_122", "hand_123"]),
            ("the mark stays", ["open_unsure", "open_formula", "open_nothing"]),
            ("real", ["the mark stays", "printed as doubtful", "taken out"]),
            ("open_nothing", ["both_typed", "other_open_nothing"]),
        ):
            for key, n in data[overall].items():
                self.assertEqual(n, sum(data[k].get(key, 0) for k in parts))


if __name__ == "__main__":
    unittest.main()
