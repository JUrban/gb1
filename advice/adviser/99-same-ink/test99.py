"""Checks for study 99, including an independent recount from coordinates."""

import importlib.util
import shutil
import subprocess
import tempfile
import unittest
from collections import Counter, defaultdict
from pathlib import Path

import places99 as p
import replay99 as r


class TestLocations(unittest.TestCase):
    def test_probes(self):
        line = [
            (i, s, [i * 2, i * 3], i * 5) for i, s in [(1, "a"), (3, "b"), (4, "a")]
        ]
        self.assertEqual(
            list(p.probes(line, 0, False)),
            [("next", 1, 3, 2, 15), ("repeat", 1, 4, 2, 20), ("next", 3, 4, 6, 20)],
        )
        self.assertIsNone(p.compare(None, p.point(10, 20), None))
        with self.assertRaises(ValueError):
            p.compare((1, 1, 2, 3), p.point(1, 1), None)

    def test_recount(self):
        # Compare direct distances for all eligible combinations, without the
        # worker matcher or the pairing function used to generate the table.
        tally = defaultdict(Counter)
        for page, rows in p.sites().items():
            hand = page in (122, 123)
            for _, line, _ in rows:
                for i, symbol, positions, _ in line:
                    kinds = {
                        "next": lambda j, t, i=i: j > i,
                        "repeat": lambda j, t, i=i, symbol=symbol: (
                            j > i and t == symbol
                        ),
                    }
                    if hand:
                        kinds["own"] = lambda j, t, i=i: j == i
                    for kind, eligible in kinds.items():
                        choices = [(j, y) for j, t, _, y in line if eligible(j, t)]
                        if not choices:
                            continue
                        _, dest = min(choices)
                        for reader, source in zip(p.READERS, positions, strict=True):
                            group = f"{page}/{reader}" if hand else "numbered/pair"
                            counts = tally[f"{group}/{kind}"]
                            dx, dy = [
                                abs(v - w)
                                for v, w in zip(source[:2], dest[:2], strict=True)
                            ]
                            counts.update(
                                pairs=1,
                                no_mask=int(max(dx, dy) <= 80),
                                locator=int(dx <= 25 and dy <= 35),
                            )
                            if not hand:
                                break
        result = r.load(p.HERE / "places.json")["counts"]
        self.assertEqual(set(tally), set(result))
        for k, values in tally.items():
            for key, value in values.items():
                self.assertEqual(result[k][key], value, (k, key))
            self.assertEqual(result[k]["missing"], 0)

    def test_false_matches(self):
        saved = r.load(p.HERE / "places.json")
        for reader in p.READERS:
            for page, own, wrong in [(122, 25, 6), (123, 14, 3)]:
                prefix = f"{page}/{reader}/"
                self.assertEqual(saved["counts"][prefix + "own"]["default"], own)
                self.assertEqual(saved["counts"][prefix + "next"]["default"], wrong)
        self.assertEqual({x["row"] for x in saved["examples"]}, {"p122_r14"})
        mask = p.ink(122)
        ids = {
            p.lm.ink_at(mask, p.point(*xy))
            for e in saved["examples"]
            for xy in e["points"]
        }
        self.assertEqual(len(ids), 1)
        self.assertEqual(list(mask[1][ids.pop()][2:]), [1818, 878, 130009])

    def test_publisher(self):
        data = r.load(p.HERE / "replay.json")
        real = data["archive"]
        self.assertTrue(real["control_scores_match"])
        self.assertEqual(len(real["controls_same"]), 8)
        self.assertTrue(all(real["controls_same"].values()))
        self.assertEqual(len(real["asked"]), 10)
        self.assertTrue(all(a["matches_archive"] for a in real["asked"].values()))
        self.assertEqual(
            [k for k, a in real["asked"].items() if not a["same"]], [r.CASE]
        )
        observed = real["asked"][r.CASE]
        self.assertEqual(observed["published"][:2], observed["candidate"][:2])
        self.assertNotEqual(observed["published"][2], observed["explicit"][2])
        test = data["synthetic_67"]
        self.assertTrue(test["alike"])
        self.assertFalse(test["same"])
        self.assertEqual(test["published"], test["explicit"])
        self.assertEqual(test["published"][0], "printed")
        self.assertEqual(test["candidate"], observed["candidate"])

    def test_h84_points(self):
        # The 12 other pairs include ranges. Do not turn them into centres.
        names = {x["name"] for x in r.load(r.ARCHIVE / "places.json")["places"]}
        answers = [
            p.lm.read_answers(r.ARCHIVE / n / "answers.tsv", names) for n in p.READERS
        ]
        hits = {}
        for name in names:
            a, b = [p.lm.place_of(x[name][2]) for x in answers]
            if a[:2] == a[2:] and b[:2] == b[2:]:
                hits[name] = p.compare(a, b, None)["locator"]
        self.assertEqual(len(hits), 6)
        self.assertEqual([k for k, v in hits.items() if not v], [r.CASE])

    def test_patch_branches(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "version.py"
            shutil.copyfile(p.ROOT / "scripts/loop_marks.py", copy)
            subprocess.run(
                [
                    "patch",
                    "--batch",
                    "--fuzz=0",
                    str(copy),
                    str(p.HERE / "candidate.patch"),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                cwd=tmp,
            )
            spec = importlib.util.spec_from_file_location("candidate", copy)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            module.HERE = str(p.ROOT)
            for pair, proposal, current, expected in [
                (("$x$", "$x$"), "$x$", "$a$", "printed"),
                (("$x$", "$x$"), None, None, "printed as doubtful"),
                (("$x$", "$a$"), "$x$", None, "printed as doubtful"),
                (("nothing", "nothing"), "-", "$x$", "taken out"),
                (("nothing", "nothing"), None, None, "taken out"),
            ]:
                args = (
                    dict(zip(p.READERS, pair, strict=True)),
                    proposal,
                    current,
                    [],
                    p.READERS,
                )
                for same in [True, None]:
                    self.assertEqual(module.decide2(*args, same_ink=same)[0], expected)
                self.assertIsNone(module.decide2(*args, same_ink=False)[1])


if __name__ == "__main__":
    unittest.main()
