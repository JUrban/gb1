"""Small checks without a manuscript or a private run."""

import json
import random
import tempfile
import unittest
from itertools import product
from pathlib import Path

from endings import variants
from grammar import delta, early, measure
from transfer import ROOT, banks, best, distance, load, sheet


class Cases(unittest.TestCase):
    def test_denominator(self):
        rows = [(["wort"], ["mehr"]), (["wort"], ["weil"])]
        s, _p, _v = sheet(rows + [(["wort"], ["wort"])] * 4)
        self.assertEqual(set(s["wort"]), {"mehr", "weil"})
        s, p, _v = sheet(rows + [(["wort"], ["wort"])] * 5)
        self.assertNotIn("wort", s)
        self.assertEqual(set(p["wort"]), {"mehr", "weil"})

    def test_pools(self):
        pools = banks([(1, 2), (1, 3), (2, 1), (3, 1)], (1, 2), {1: 0, 2: 0, 3: 1})
        self.assertEqual(pools["local_rows"], [(1, 3), (2, 1)])
        self.assertEqual(pools["other_pages"], [(2, 1), (3, 1)])
        self.assertEqual(pools["far_pages"], [(3, 1)])
        self.assertFalse(any((1, 2) in v for v in pools.values()))

    def test_brute(self):
        rng = random.Random(67)
        alphabet = "abc"
        for _ in range(100):
            h, r = [rng.choices(alphabet, k=rng.randrange(5)) for _ in range(2)]
            d = {x: set(rng.choices(alphabet, k=2)) for x in alphabet}
            v = set(rng.choices(alphabet, k=2))
            for pool, b in [(d, d), (v, {x: v for x in alphabet})]:
                choices = product(*(b[x] | {x} for x in h))
                self.assertEqual(
                    best(h, r, pool), min(distance(seq, r) for seq in choices)
                )

    def test_mark(self):
        self.assertIn("prädikaten", variants("prädikate"))
        self.assertNotIn("ein", variants("eis"))
        a = ["bei", "prädikate", "und", "ding"]
        b = ["bei", "prädikaten", "und", "dinge"]
        self.assertEqual(
            list(delta(a, b)), [(1, "prädikate", True), (3, "ding", False)]
        )
        r = ["bei", "prädikate", "und", "dinge"]
        z = measure([(a, b)], r)
        self.assertEqual((z["prep_net"], z["rest_net"], z["all_net"]), (-1, 1, 0))
        self.assertEqual(list(delta(["dinge"], ["die", "dingen"])), [])

    def test_early(self):
        names = {
            p: n
            for n, p in load(ROOT / "annotations/ms1927/mapping.json")["pages"].items()
            if p and p <= 11
        }
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            refs = []
            for p, n in names.items():
                total = 1000 if p == 1 else 152 if p == 3 else 151
                if p not in (5, 11):
                    refs.append({"page": p, "text": "wort " * total})
                for sub, loss in (("readings", 832), ("other", 602)):
                    q = folder / sub / (n + ".json")
                    q.parent.mkdir(exist_ok=True)
                    words = (
                        "wort " * total
                        if p != 1
                        else "wort " * (total - loss) + "test " * loss
                    )
                    q.write_text(json.dumps({"lines": [{"line": 0, "lm_text": words}]}))
            key = folder / "ref.json"
            key.write_text(json.dumps(refs))
            self.assertEqual(early(folder, folder, key, "other")["total"]["text"], 602)
            for rec in refs:
                if rec["page"] == 1:
                    rec["text"] = "wort " * 998
            key.write_text(json.dumps(refs))
            repaired = early(folder, folder, key, "other")["total"]
            self.assertEqual(
                (repaired["n"], repaired["first"], repaired["text"]), (2207, 830, 600)
            )
            with self.assertRaises(ValueError):
                early(folder, folder, key, "readings")


if __name__ == "__main__":
    unittest.main()
