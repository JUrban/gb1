"""Unit tests and independent recounts from the off-tree tiles."""

import json
import os
import unittest
from pathlib import Path
from statistics import median

import numpy as np

import diagnose95 as d

a = d.a
c = d.c
HERE = Path(__file__).resolve().parent


def word(j, k, x, w="dinge"):
    return c.Word(3, j, k, w, (x - 5, 0, x + 5, 100), 1000, False)


def independently(tile):
    h, w = tile.shape
    columns = np.arange(w)
    good = []
    for x in columns:
        y = np.where(tile[:, x] != 0)[0]
        # Compare two central samples without division.
        if y[(len(y) - 1) // 2] + y[len(y) // 2] <= h - 1:
            good.append(x)
    return None if not good else (w - 1 - int(max(good))) / h


class TestPosition(unittest.TestCase):
    def test_selection(self):
        early = word(1, 0, 200)
        late = word(1, 2, 860)
        near = word(2, 0, 620)
        rows = c.select([late, word(1, 1, 640), early, near])
        self.assertEqual(rows["row"], [(early, late)])
        self.assertEqual(rows["geometry"], [(near, late)])
        self.assertTrue(c.far(word(2, 3, 600), word(2, 4, 750)))
        self.assertFalse(c.far(word(2, 3, 600), word(2, 4, 749)))

    def test_closest(self):
        items = [word(j, k, 250 + 500 * k) for j in [6, 9, 1, 12] for k in [0, 1]]
        rows = c.select(items + [word(9, 3, 245, "dingen")])
        self.assertEqual([w.line for w in rows["parallel"][0]], [6, 6, 9, 9])
        first, second = rows["positive"][0]
        self.assertEqual((first.line, first.k, second.word), (1, 0, "dingen"))
        self.assertLess(second.x, first.x)

    def test_exclusions(self):
        groups = c.panels()
        for k, g in groups.items():
            for seq in g.values():
                for case in seq:
                    self.assertTrue(all(w.page not in c.EXCLUDE for w in case))
                    self.assertTrue(all(not w.approx or k == "inclusive" for w in case))
        self.assertTrue(set(a.TARGET).isdisjoint({w.key for w in c.requested(groups)}))

    def test_no_substitution(self):
        x, y = word(2, 1, 250), word(3, 4, 780)
        summary = a.paired([(x, y)], {x.key: 0.5}, 0.4)
        self.assertEqual((summary["selected"], summary["n"]), (1, 0))

    def test_criterion(self):
        hits = a.signs([0, 0.5, -0.5, 0.1], 0.5)
        self.assertEqual(
            [hits[k] for k in ("at_least", "at_most_minus", "zero")], [1, 1, 1]
        )
        self.assertTrue(d.clean(dict(written="ist", norm="ist", logp="-1")))
        self.assertFalse(d.clean(dict(written="ist,", norm="ist", logp="0")))

    def test_thresholds(self):
        x = json.loads((HERE / "check.json").read_text())["ink"]
        for k in ("0.4", "0.55", "0.7"):
            self.assertEqual(
                [len(v) for v in x["108"][k]["candidates"].values()], [1] * 4
            )
            for page, kind, separate in [
                ("89", "largest", True),
                ("89", "upper_first_only", False),
                ("108", "largest", True),
            ]:
                p, q = x[page][k][kind]["right"]
                self.assertEqual(p < q, separate)
        default = x["108"]["0.55"]["largest"]
        self.assertEqual(
            default,
            json.loads((HERE / "results.json").read_text())["target"]["distances"],
        )

    @unittest.skipUnless(
        os.getenv("TILES95"), "set TILES95 to the external collection directory"
    )
    def test_tiles(self):
        report = json.loads((HERE / "results.json").read_text())
        with np.load(
            Path(os.environ["TILES95"]) / "tiles.npz", allow_pickle=False
        ) as f:
            vals = {k: independently(f[k]) for k in f.files}
        for mode, groups in c.panels().items():
            for kind in ("row", "geometry", "positive"):
                diffs = [
                    vals[y.key] - vals[x.key]
                    for x, y in groups[kind]
                    if vals.get(x.key) is not None and vals.get(y.key) is not None
                ]
                data = report[mode][kind]
                self.assertEqual(len(diffs), data["n"])
                self.assertEqual(median(diffs), data["median"])
                self.assertEqual(sum(z > 0 for z in diffs), data["positive"])
                self.assertEqual(sum(z < 0 for z in diffs), data["negative"])
                self.assertEqual(
                    sum(z >= min(report["target"]["delta"]) for z in diffs),
                    data["at_least"],
                )


if __name__ == "__main__":
    unittest.main()
