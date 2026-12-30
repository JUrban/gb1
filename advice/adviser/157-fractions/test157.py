"""Independent text, image and search checks on the development examples."""

import unittest
from collections import Counter
from itertools import combinations
from math import prod

import numpy as np

import audit157 as audit
import numerator157 as noise
import parallel157 as p
import questions157 as q

t, d, l = p.t, p.d, p.d.l


class Proof(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n, cls.solutions = t.search()

    def test_skeleton(self):
        self.assertEqual((len(t.RULES), len(t.KEY)), (15, 24))
        self.assertEqual(prod(map(len, t.OPTIONS)), 204073344)
        self.assertEqual(t.UNCERTAIN, (17, 20))
        self.assertEqual(Counter(t.AGREED.values()), {2: 6, 4: 8, 8: 8})
        self.assertEqual(sum(len(o) == 1 for o in t.OPTIONS), 4)
        self.assertEqual(t.TARGET.bit_count(), 502)

    def test_independent_search(self):
        skeleton, digits = audit.parse("c")
        self.assertEqual((skeleton, digits), audit.parse("f"))
        self.assertEqual(digits, tuple(int(x.strip("[]")) for x in t.KEY))
        readings = list(audit.forward(skeleton))
        self.assertEqual(len(readings), self.n)
        self.assertEqual(self.n, 323)
        self.assertEqual(sorted(ds for ds, ok in readings if ok), self.solutions)
        self.assertEqual({(ds[17], ds[20]) for ds, ok in readings}, {(4, 4)})

        def fixed(tables):
            return sum(len(set(col)) == 1 for col in zip(*tables, strict=True))

        passed = list(filter(t.early, self.solutions))
        self.assertEqual(
            [fixed([ds for ds, _ in readings]), fixed(self.solutions), fixed(passed)],
            [11, 14, 22],
        )
        self.assertEqual([ds for ds in self.solutions if max(ds[:7]) <= 4], passed)
        self.assertEqual(list(filter(q.ascending, passed)), [digits])
        self.assertEqual(
            [
                sum(t.compatible(ds, r) for ds in self.solutions)
                for r in (None, *t.ROWS)
            ],
            [1, 1, 2, 1],
        )

        # Each survivor gives the same collection of unordered Horn rules.
        def content(ds):
            forms = (t.instantiate(r, ds) for r in t.RULES)
            return sorted((sorted(r[:-1]), r[-1]) for r in forms)

        for ds in self.solutions:
            self.assertEqual(content(ds), content(digits))

    def test_numerator(self):
        cases = list(noise.replay())
        self.assertEqual(
            (
                len(cases),
                sum(n > 0 for _, _, n, _ in cases),
                sum(bool(h) for *_, h in cases),
            ),
            (72, 30, 13),
        )
        self.assertEqual(
            [(i, num) for i, num, n, pairs in cases if set(pairs) - {(4, 4)}], [(17, 7)]
        )
        self.assertEqual(noise.perturb(17, 7)[0], 323)

    def test_asking(self):
        ds = self.solutions
        self.assertEqual(len(ds), 8)
        self.assertFalse(list(q.distinguish(ds, 2)))
        triples = list(q.distinguish(ds, 3))
        self.assertEqual((len(triples), triples[0]), (32, (0, 2, 11)))
        self.assertEqual(len({tuple(s[i] for i in triples[0]) for s in ds}), 8)
        self.assertFalse(list(q.distinguish(ds, 5, 2)))
        checks = list(q.distinguish(ds, 6, 2))
        self.assertEqual(len(checks), 36)
        for subset in combinations(checks[0], 5):
            self.assertEqual(len({tuple(s[i] for i in subset) for s in ds}), 8)
        self.assertEqual(
            list(q.distinguish(list(filter(t.early, ds)), 1)), [(11,), (12,)]
        )


class Photograph(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.images = l.masks()

    def test_location(self):
        self.assertNotEqual(l.f.pages()[39], l.f.pages()[40])
        totals = {"scaled": Counter(), "fixed": Counter()}
        for mode, page, stats in l.locate(self.images):
            totals[mode].update(stats)
            if mode == "scaled":
                self.assertEqual(stats["matched"], {38: 13, 39: 7, 40: 13}[page])
        self.assertEqual(
            totals["scaled"],
            {
                "targets": 35,
                "peaks": 53,
                "matched": 33,
                "strict": 33,
                "groups": 36,
                "kept": 32,
            },
        )
        self.assertEqual(totals["fixed"]["matched"], 17)
        self.assertNotIn("$", l.f.rows([38])[38, 6][1])
        self.assertIn(6, [row for _, _, row in l.annotations(38)])

    def test_digits(self):
        v = d.features(self.images[40])
        self.assertEqual(v.shape, (24, 1024))
        np.testing.assert_allclose(np.linalg.norm(v, axis=1), 1)
        for row in t.ROWS:
            only = {i: k for i, k in t.AGREED.items() if t.LINES[i] != row}
            self.assertEqual(d.scores(v, row, np.max), d.scores(v, row, np.max, only))
        self.assertEqual(dict(d.replay(v)), {"max": (22, 22, 22), "mean": (22, 22, 22)})
        self.assertEqual(p.simple(v, np.max), (22, (4, 4)))
        self.assertEqual(p.simple(v, np.mean), (22, (4, 4)))
        self.assertEqual(
            p.jitter(self.images[40], False, np.max),
            {(22, (4, 4)): 20, (20, (4, 4)): 5},
        )
        hist = p.sample(v, 7)
        self.assertEqual(hist.total(), 140)
        self.assertEqual(sum(n for (_, pair), n in hist.items() if pair == (4, 4)), 104)

    def test_other_photo(self):
        for aspect, expected in [(False, (7, 15, (4, 8))), (True, (6, 16, (4, 4)))]:
            matches = list(p.compare(self.images, aspect))
            self.assertEqual(p.summary(matches), expected)
            self.assertEqual(
                {i for role, i, *_ in matches if role == "n"},
                {i for i, n in enumerate(t.NUMS) if n in (3, 7)},
            )

    def test_three_examples(self):
        solutions = t.search()[1]
        for aspect, proper in [(False, 88), (True, 96)]:
            trials = list(
                q.trials(d.features(self.images[40], preserve=aspect), solutions)
            )
            self.assertEqual(len(trials), 384)
            self.assertTrue(
                all(
                    r["joint"] == 19 and not r["ties"] and not r["harms"]
                    for r in trials
                )
            )
            self.assertEqual(sum(r["proper"] == 19 for r in trials), proper)
            self.assertEqual(
                Counter(r["open"] for r in trials), {4: 214, 2: 110, 8: 54, 1: 6}
            )


if __name__ == "__main__":
    unittest.main()
