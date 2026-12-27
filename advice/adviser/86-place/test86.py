"""Reference selection, measured points and blind reader round trip."""

import csv
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from unittest import TestCase

from blind86 import build
from click86 import evaluate
from score86 import run
from signs86 import HERE, POINTS, ROOT, pages, places


class TestPlace(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.images = pages()

    def test_inventory(self):
        items = list(places())
        self.assertEqual(len({k for k, *_ in items}), 29)
        for role, counts in [
            ("ref", {"A": 5, "a": 3, "w": 6}),
            ("check", {"A": 6, "a": 5, "w": 2}),
            ("query", {"?": 2}),
        ]:
            self.assertEqual(Counter(c for _, r, c, _, _ in items if r == role), counts)
        first = {}
        with (ROOT / "transcription/occurrences.tsv").open() as f:
            for rec in csv.DictReader(f, delimiter="\t"):
                p = int(rec["page"])
                if (
                    p in {25, 45, 64, 67, 85, 91, 113}
                    or rec["norm"] != "auch"
                    or rec["alignment"] != "hand"
                ):
                    continue
                first.setdefault(p, int(rec["line"]))
        expect = [
            (p, first[p]) for p in sorted(first, key=lambda p: (abs(p - 67), p))[:6]
        ]
        self.assertEqual(
            [(p, int(k[3:5])) for k, r, c, p, _ in items if c == "w" and r == "ref"],
            expect,
        )
        for k, r, _, p, (a, b, u, v) in items:
            h, w = self.images[p].shape
            self.assertTrue(2 <= a < u <= w - 2 and 2 <= b < v <= h - 2)
            if r == "query":
                x, y = POINTS[k]
                self.assertTrue(a <= x < u and b <= y < v)
        for key, reader in zip(POINTS, ("opus", "sonnet"), strict=True):
            path = (
                ROOT / "annotations/gaps2930/unread_marks_h84" / reader / "answers.tsv"
            )
            row = next(
                line
                for line in path.read_text().splitlines()
                if line.startswith("p067_l01\t")
            )
            self.assertIn(str(POINTS[key]), row)

    def test_windows(self):
        out = list(run(self.images))
        self.assertEqual(len(out), 36)
        shapes = [r for r in out if r["method"] != "size"]
        self.assertEqual(len(shapes), 24)
        for r in shapes:
            self.assertEqual(r["picks"], ["A", "w"])
            self.assertFalse(any(r["changes_on_removal"].values()))
            self.assertEqual(sum(r["correct"]) + len(r["errors"]), 13)
        self.assertEqual(
            Counter(sum(r["correct"]) for r in shapes if r["pad"] == 0), {12: 11, 13: 1}
        )

    def test_clicks(self):
        out = evaluate(self.images)
        for m in ("chamfer", "cosine"):
            for k, c in (
                ("67.01L", "A"),
                ("67.01R", "w"),
                ("67.11A3", "a"),
                ("67.11a2", "A"),
            ):
                self.assertEqual(out[k][m + "_grid"], {c: 9})
            self.assertTrue(
                all(
                    sum(v[m + "_grid"].values()) == 9
                    for v in out.values()
                    if v["role"] != "ref"
                )
            )

    def test_packet(self):
        with self.assertRaises(ValueError):
            build(HERE / "no-output", {})
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "study"
            build(dest, self.images)
            packet = dest / "packet"
            key = json.loads((packet / "host-only.json").read_text())["judges"]
            self.assertNotEqual(key["one"], key["two"])
            for judge, pairs in key.items():
                folder = packet / judge
                self.assertEqual(
                    {f.name for f in folder.iterdir()},
                    {"TASK.md", "items.png", "items", "exemplars.png"},
                )
                self.assertEqual(len(list((folder / "items").glob("*.png"))), 15)
                self.assertEqual(sum(not val for k, val in pairs.values()), 2)
                # Synthetic answers only. Never counted as a reader run.
                rows = [
                    f"{i}\t{v or 'cannot tell'}\t0\tsynthetic"
                    for i, (_, v) in pairs.items()
                ]
                (folder / "answers.tsv").write_text("\n".join(rows) + "\n")
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(ROOT / "scripts/letter_check.py"),
                    "score",
                    str(packet),
                ],
                check=True,
            )
            for result in json.loads((packet / "score.json").read_text()).values():
                self.assertEqual(result["counts"]["hidden controls: right"], 13)
                self.assertEqual(list(result["asked"].values()), ["cannot tell"] * 2)
