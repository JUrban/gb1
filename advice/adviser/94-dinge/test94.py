"""Independent small checks plus a recomputation from public aggregates."""

import json
import unittest
from pathlib import Path

import numpy as np

import collect94 as c
import robust94 as r
import score94 as s

HERE = Path(__file__).resolve().parent


class TestParallels(unittest.TestCase):
    def test_select(self):
        bases, pages = c.inventory()
        self.assertFalse(set(pages) & c.SKIP)
        keys = {k for group in pages.values() for k, _, _ in group}
        self.assertNotIn("039.11.11", keys)
        self.assertNotIn("dinge", bases)
        self.assertLessEqual(c.TARGETS | c.GALLERY, keys)
        for p in [108, 123]:
            self.assertTrue(all(w in c.FOCUS for k, w, b in pages[p]))
        self.assertEqual(len(bases), 65)

    def test_gallery(self):
        meta = {
            k: dict(photo=photo, status="ok")
            for k, photo in zip("abcdefghij", "ABCACDEFGH", strict=True)
        }
        meta["f"]["status"] = "empty"
        self.assertEqual(s.bank_for("jihgfedcba", "a", "b", meta), list("cghi"))

    def test_direction(self):
        x = np.eye(18, dtype=np.uint8)
        y = np.fliplr(x).copy()
        f = {
            k: s.features(tile) for k, tile in [("a", x), ("b", y), ("c", x), ("d", y)]
        }
        for reverse, k in [(False, "c"), (True, "d")]:
            d = s.compare("a", "b", [k], reverse, f)
            self.assertEqual([d[m] for m in s.VIEWS], [1] * 3)
            self.assertEqual(d["width"], 0.5)

    def test_run(self):
        tile = np.zeros((5, 10), np.uint8)
        tile[[0, 0, 0, 0, 0, 0, 2, 4, 3, 4], np.arange(10)] = 1
        self.assertEqual(r.remaining(tile, 0.5), 3 / 5)
        self.assertEqual(r.remaining(tile, 0.4), 4 / 5)
        self.assertEqual(s.hump(tile), 1 / 5)
        tile[0, :] = 1
        self.assertEqual(r.remaining(tile, 0.5), 0)

    def test_scores(self):
        data = json.loads((HERE / "results.json").read_text())
        for key, by_word in data["counts"].items():
            table = data["summary"][key]
            self.assertEqual(len(by_word), table["pairs"])
            n = sum(row["n"] for row in by_word.values())
            self.assertEqual(n, table["comparisons"])
            for metric in set(table) & set(s.METRICS):
                mac = np.mean([v[metric] / v["n"] for v in by_word.values()])
                pooled = sum(v[metric] for v in by_word.values()) / n
                self.assertAlmostEqual(mac, table[metric]["macro"], delta=0.0000051)
                self.assertAlmostEqual(pooled, table[metric]["pooled"], delta=0.0000051)
        for w, v in data["counts"]["matched_long"].items():
            self.assertEqual(v["n"], data["counts"]["matched_short"][w]["n"])
        self.assertEqual(data["summary"]["short"]["comparisons"], 804)
        self.assertEqual(data["panel"]["cards"]["11"]["word"], "dingen")

    def test_report(self):
        data = json.loads((HERE / "robust.json").read_text())
        for low, check in data["by_low"].items():
            self.assertTrue(all(g > 0 for g in check["gaps"]))
            for side in ("right", "whole"):
                within, across = check["separation"][side]
                self.assertLess(within, across)
            for idx in range(len(r.DEPTHS)):
                vals = check["local"]
                short = [vals[k]["remaining"][idx] for k in ("108.13.08", "108.14.07")]
                long = [vals[k]["remaining"][idx] for k in ("108.13.13", "108.14.12")]
                self.assertLess(max(short), min(long), (low, idx))
        for i in range(len(r.DEPTHS)):
            self.assertEqual(sum(row[i][1] for row in data["controls"].values()), 42)


if __name__ == "__main__":
    unittest.main()
