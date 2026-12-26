"""Small counterexamples and exhaustive checks with no private inputs."""

import itertools
import json
import tempfile
import unittest
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

import numpy as np

import source62
from audit62 import carry, count, place, trace
from rank62 import Site, rank, select
from review62 import rewrite
from source62 import Row


def walks(a, b, i=0, j=0):
    if i == len(a):
        yield len(b) - j, ()
        return
    for cost, tail in walks(a, b, i + 1, j):
        yield 1 + cost, (None,) + tail
    if j < len(b):
        for cost, tail in walks(a, b, i, j + 1):
            yield 1 + cost, tail
        for cost, tail in walks(a, b, i + 1, j + 1):
            same = a[i] == b[j]
            yield cost + (not same), (j if same else None,) + tail


class Lattice(unittest.TestCase):
    def test_exhaustive(self):
        strings = [s for n in range(4) for s in itertools.product("ab", repeat=n)]
        for a, b in itertools.product(strings, repeat=2):
            paths = list(walks(a, b))
            d = min(c for c, _ in paths)
            opt = [t for c, t in paths if c == d]
            found = trace(a, b)
            for i in range(len(a)):
                js = {z[i] for z in opt}
                self.assertEqual(i in found.missed, js == {None})
                self.assertEqual(i in found.mixed, None in js and len(js) > 1)
                self.assertEqual(
                    found.fixed.get(i), next(iter(js)) if len(js) == 1 else None
                )

    def test_spans(self):
        for a, b, q, status in [
            ("aa", "aa", "a", "repeated"),
            ("ab", "acb", "ab", "not_intact"),
            ("ba", "baa", "a", "not_intact"),
            ("ab", "cab", "ab", "intact"),
            ("ab", "ab", "c", "absent"),
            ("ab", "ab", "", "nonlexical"),
        ]:
            self.assertEqual(carry(a, q, trace(a, b).fixed)[0], status)

    def test_stable_evidence(self):
        reply = {
            "checks": [
                {"word": "die zahl", "verdict": "confirmed", "sure": 93},
                {"word": "zahl", "verdict": "confirmed", "sure": 88},
                {"word": "die", "verdict": "unsure", "sure": 99},
            ]
        }
        r = Row(0, 1, 1, "", "die zahl", "die zahl", "die zahl ist", reply)
        final, sets, conf, _ = place(r)
        self.assertEqual(conf, {1: 88})
        self.assertEqual(sets["both"], {0, 2})
        self.assertEqual(place(replace(r, ref="anders")), place(r))
        self.assertEqual(final, ["die", "zahl", "ist"])

    def test_overlap(self):
        c = count(6, {0, 2, 5}, {1, 4}, set(), {1, 2, 4})
        self.assertEqual((c["next"], c["next_bad"], c["expected"]), (3, 2, 2))
        c = count(6, {0, 2}, {3, 5}, set(), {3, 5})
        self.assertEqual(c["next"], 2)
        choice = list(itertools.combinations([1, 3, 4, 5], 2))
        self.assertEqual(
            c["expected"],
            Fraction(sum(len(set(q) & {3, 5}) for q in choice), len(choice)),
        )
        self.assertEqual(c["matched"], 1)
        self.assertEqual(count(0, set(), set(), set(), set())["next"], 0)

    def test_mask(self):
        self.assertEqual(
            rewrite("¤ (die) 2 „Straße“.", 1, "[10]"), ("Straße", "¤ (die) 2 „[10]“.")
        )
        self.assertEqual(rewrite("ein ein", 1, "kein"), ("ein", "ein kein"))


class Priority(unittest.TestCase):
    def example(self):
        return [
            Site(
                0,
                1,
                i // 2,
                i % 2,
                (i, 0, 0, 0, 0, 0, i < 3, False, 0, 0, 0),
                i % 3 == 0,
                i >= 6,
            )
            for i in range(8)
        ]

    def test_tied_costs(self):
        batch = self.example()
        stats = select(batch, [2, 1, 1, 1, 1, 1, 1, 0])
        counts = []
        for a, b in itertools.combinations(range(1, 7), 2):
            sample = [batch[i] for i in (0, a, b)]
            counts.append(
                (
                    sum(s.bad for s in sample),
                    len({s.line for s in sample if not s.opened}),
                )
            )
        for k, j in [("bad", 0), ("new_rows", 1)]:
            self.assertEqual(stats[k], Fraction(sum(v[j] for v in counts), len(counts)))

    def test_held_labels_invisible(self):
        train = self.example()
        test = [replace(s, page=3, fold=1) for s in train]
        a = rank(train, test)
        b = rank(train, [replace(s, bad=not s.bad) for s in test])
        for k, v in a.items():
            np.testing.assert_array_equal(v, b[k])
        with self.assertRaises(ValueError):
            rank(train, train)


class Adapter(unittest.TestCase):
    def test_synthetic_receipt_boundary(self):
        body = json.dumps(
            {
                "lines": [
                    {"line": 1, "text": "ein"},
                    {"line": 2, "text": "zwei", "approx": True},
                ]
            }
        ).encode()
        summary = {
            "1": {"rows": 1, "words": 1, "errors": {"qwen_text": 1, "qwen_ink": 0}}
        }
        passes = [{"01": {"strict": "eins"}}, {"01": {"final": "ein", "checks": []}}]
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(source62, "primary", return_value=(None, {}, summary)),
            patch.object(source62, "roster", return_value=({}, {1: 0})),
            patch.object(source62, "reader", return_value=(passes, {}, {})),
            patch.object(
                source62,
                "projection",
                return_value=([{"line": 1, "lm_text": "ei"}], source62.digest(body)),
            ),
        ):
            root = Path(tmp)
            page = root / "data/cv/a1_lmb/p001.json"
            page.parent.mkdir(parents=True)
            page.write_bytes(body)
            self.assertEqual(
                list(source62.local(root, root, root)),
                [Row(0, 1, 1, "ein", "ei", "eins", "ein", passes[1]["01"])],
            )
            page.write_bytes(body + b" ")
            with self.assertRaises(ValueError):
                list(source62.local(root, root, root))


if __name__ == "__main__":
    unittest.main()
