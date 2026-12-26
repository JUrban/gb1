"""Unit and snapshot checks. Set CENSUS79 to include the photograph replay."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cues79 as c
import packet79 as p


def snapshot(name):
    return json.loads((HERE / name).read_text())


class Cues(unittest.TestCase):
    def test_order(self):
        self.assertEqual(c.signature("kein keine keinem!"), ("kein",) * 3)
        self.assertEqual(
            c.signature("gebundene & freie. MÜSSEN kann könnte"),
            ("gebunden", "frei", "muss", "kann", "kann"),
        )
        self.assertEqual(c.signature("allerdings Beweisbarkeit unbekannt"), ())
        self.assertNotEqual(c.signature("nicht nur"), c.signature("nur nicht"))
        self.assertEqual(c.signature("nicht nur", "scope"), ("nur",))
        self.assertTrue(c.flags(("nur", "nur", "nun")))

    def test_unanimous_omission(self):
        missed = c.Line((1, 1), 1, "ohne freie Variablen", ("freie", "freien", "freie"))
        recovered = c.Line((1, 2), 1, "kein", ("", "kein", "kein"))
        changed = c.Line((1, 3), 1, "a", ("a", "b", "b"))
        out = c.evaluate([missed, recovered, changed])
        self.assertEqual(out["review"]["caught"], 0)
        self.assertEqual(out["review"]["flags"], 1)
        self.assertEqual(out["review"]["agreed_error"], 1)
        self.assertAlmostEqual(out["review"]["random_expected"], 0.333)
        self.assertEqual(c.distance(("a", "b"), ("b", "a")), 2)

    def test_replay(self):
        a = c.analyze()
        self.assertEqual(json.loads(json.dumps(a)), snapshot("counts.json"))
        self.assertEqual(a["errors"], dict(a1=951, text=630, image=491))
        self.assertEqual(a["token_count"], 3247)
        self.assertEqual(len(a["residuals"]), a["all"]["stages"]["image"]["different"])
        self.assertEqual(
            sum(q["flagged"] for q in a["residuals"].values()),
            a["all"]["review"]["caught"],
        )
        self.assertTrue(all(k[0] not in c.RESERVED for k in c.dataset()))


class Pilot(unittest.TestCase):
    def test_sheet(self):
        rows, coverage = p.make()
        self.assertEqual(coverage, snapshot("coverage.json"))
        for arm, v in rows.items():
            self.assertEqual(v.keys(), rows["reference"].keys())
            self.assertEqual(len(v), 27)
            self.assertNotIn("p90 r", p.render(v, False))
            self.assertNotIn("p92 r", p.render(v, True))
            for k, t in v.items():
                self.assertNotIn("¤", t)
                self.assertEqual(
                    p.FORMULA.findall(t), p.FORMULA.findall(rows["reference"][k])
                )
            for k in [(90, 17), (90, 20), (92, 20), (120, 5)]:
                self.assertEqual(v[k], rows["reference"][k])
            if arm in ("missing", "reversed"):
                self.assertEqual(
                    [k for k, t in v.items() if t != rows["image"][k]], [p.FOCUS]
                )
                self.assertEqual(p.render(v, True), p.render(rows["image"], True))
        self.assertIn("[keine?]", rows["image"][120, 5])
        self.assertIn("mit freien variablen", rows["reversed"][p.FOCUS])
        self.assertNotIn("variablen", rows["missing"][p.FOCUS])
        self.assertIn("empirisch", rows["image"][90, 25])
        self.assertNotIn("empirisch", rows["a1"][90, 25])
        with self.assertRaises(ValueError):
            p.restore("¤", [])

    def test_build(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "out"
            rows, _ = p.make()
            p.build(path, rows, 12)
            assignment = json.loads((path / "host-only.json").read_text())
            self.assertEqual(sorted(assignment.values()), sorted(p.ARMS))
            self.assertEqual(len(list(path.rglob("*.md"))), 10)
            for reader, arm in assignment.items():
                for stage in (1, 2):
                    self.assertEqual(
                        (path / f"round{stage}" / reader / "READ.md").read_text(),
                        p.render(rows[arm], stage == 2),
                    )
            with self.assertRaises(FileExistsError):
                p.build(path, rows, 12)
            with self.assertRaises(ValueError):
                p.build(HERE, rows, 12)


class Shapes(unittest.TestCase):
    @unittest.skipUnless(os.getenv("CENSUS79"), "need study 32 inventory")
    def test_census(self):
        import ink79

        data = ink79.score(Path(os.environ["CENSUS79"]))
        self.assertEqual(json.loads(json.dumps(data)), snapshot("ink.json"))
        self.assertEqual(
            data["methods"]["shape"]["validation"],
            {"können": [13, 13], "nur": [22, 24]},
        )
        self.assertFalse(any(r["address"][0] == 92 for r in data["all_neighbours"]))


if __name__ == "__main__":
    unittest.main()
