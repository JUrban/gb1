"""Exercise document matching, fold isolation and proof-level review policies."""

import base64
import io
import re
import unittest
from contextlib import redirect_stdout
from itertools import combinations
from unittest.mock import patch

import numpy as np
from PIL import Image

import queue136 as q
from archive136 import eligible, parse
from packet136 import render
from score136 import answer_sets, apply, one_error, random_gain, routes, score, split

# isort: split
from reader133 import oof


class TestQuestions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(q, "predict", wraps=q.predict) as recorder:
            cls.d = q.collect()
        cls.features = recorder.call_args.args[0]
        cls.order = q.queues(cls.d.groups, cls.d.scores)
        cls.readers = answer_sets(cls.d)
        cls.pre = eligible(cls.d.keys, cls.d.skeleton)

    def test_tex(self):
        self.assertEqual(parse(r"\overline{+(S\&\overline{P})}"), ("+SP", (0, 1)))
        self.assertEqual(parse(r"\overline{M} \to P"), ("M>P", (1, 0)))
        self.assertEqual(parse(r"-(M \& \overline{P})"), ("-MP", (0, 1)))
        self.assertIsNone(parse(r"A \& B \& C"))

    def test_isolation(self):
        d = self.d
        np.testing.assert_array_equal(
            d.scores[:, 4], oof(self.features[:, 4], d.y, d.photos)
        )
        for photo in np.unique(d.photos):
            test = d.photos == photo
            changed = q.predict(self.features, d.y ^ test, d.photos)
            np.testing.assert_array_equal(changed[test], d.scores[test])
            for method, order in q.queues(d.groups, changed).items():

                def within(indices, mask=test):
                    return [i for i in indices if mask[2 * i]]

                self.assertEqual(within(order), within(self.order[method]))

    def test_initial_and_cost(self):
        d = self.d
        self.assertEqual(score(d, [], {}), (0, 0, 0, 107, 17))
        self.assertEqual(len(d.groups), 52)
        for method, counts in {
            "ink": (2, 0, 6),
            "proof": (4, 2, 4),
            "shift": (2, 0, 4),
        }.items():
            order = self.order[method]
            self.assertEqual(sorted(order), list(range(57)))
            self.assertEqual(score(d, order[:6], self.readers["perfect"])[1], counts[0])
            self.assertEqual(score(d, order[:6], self.readers["f"])[1], counts[1])
            self.assertEqual(
                one_error(d, order[:6], self.readers["perfect"]), counts[2]
            )

    def test_conflict(self):
        d = self.d
        g = next(g for g in d.groups if g.kind == "contrast" and len(g.indices) == 2)
        a, b = g.indices // 2
        self.assertNotEqual(a, b)
        v = apply(d.initial, d.groups, [a, b], {a: (0, 0), b: (0, 0)})
        np.testing.assert_array_equal(v[g.indices], d.initial[g.indices])
        for p in d.proofs:
            self.assertTrue((p.options == v[p.idx]).all(axis=1).any())

    def test_random_by_enumeration(self):
        d = self.d
        pool = [
            d.keys.index(k)
            for k in [
                "49.28",
                "49.30",
                "49.29d",
                "49.32",
                "51.04b",
                "51.02b",
                "51.12a",
                "50.14",
            ]
        ]
        bad = self.readers["perfect"] | {pool[1]: (0, 0)}
        for r in (self.readers["f"], bad):
            results = [score(d, s, r) for s in combinations(pool, 3)]
            self.assertAlmostEqual(
                random_gain(d, pool, 3, r), np.mean([x[1] - x[2] for x in results])
            )

    def test_local_sheet(self):
        stream = io.StringIO()
        with redirect_stdout(stream):
            render(self.d)
        html = stream.getvalue()
        self.assertEqual(html.count("<details>"), 6)
        self.assertNotIn("https:", html)
        self.assertEqual(
            re.findall(r"<h2>\d · (.*?)</h2>", html),
            ["50.14", "49.32", "51.02b", "50.06b", "49.31b", "49.17"],
        )
        png = re.findall(r'data:image/png;base64,([^"]+)', html)
        self.assertEqual(len(png), 12)
        for i, data in enumerate(png):
            image = Image.open(io.BytesIO(base64.b64decode(data, validate=True)))
            self.assertEqual(image.format, "PNG")
            if i % 2 == 0:
                # 49.32 is against the right page edge. Never pad with invented ink.
                self.assertEqual(image.size, (429 if i == 2 else 464, 134))
            image.verify()

    def test_routing(self):
        d = self.d
        self.assertEqual(len(self.pre), 37)
        self.assertEqual(set(self.readers["c"]), self.pre)
        self.assertEqual(len(self.readers["f"]), 34)
        self.assertTrue(set(self.readers["f"]) <= self.pre)
        self.assertIn(
            ("51.04b.1", ["51.02b.1"]),
            list(routes(d, self.order["proof"][:6], self.readers["f"])),
        )
        revised = q.queues(d.groups, d.scores, self.pre)
        for name in ("c", "f"):
            r = self.readers[name]
            self.assertEqual(score(d, revised["proof"][:3], r)[1:], (4, 0, 111, 19))
            self.assertEqual(
                score(d, split(revised["proof"], d.photos), r)[1:], (4, 0, 111, 19)
            )
            self.assertEqual(score(d, revised["ink"][:6], r)[1], 0)
            self.assertEqual(score(d, revised["shift"][:6], r)[1], 2)
            self.assertEqual(score(d, range(57), r)[1:], (7, 0, 114, 21))


if __name__ == "__main__":
    unittest.main()
