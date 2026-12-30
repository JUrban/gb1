"""Regression checks for 154. Run with the original photos available."""

import unittest
from collections import Counter, defaultdict

import numpy as np

import links154 as l
import look154 as h


class Checks(unittest.TestCase):
    def test_parallel_substitution(self):
        # r is used by another supplier, so it must survive.
        self.assertEqual(
            l.implied(["ab", "bcd", "ref"], "rstu", (0, 1, 2)), set("abcdrefu")
        )
        choices, full, forced = l.choose(["ab", "bc"], "rsw", "abcw", np.ones((2, 2)))
        self.assertEqual(set(full), {(0, 1), (1, 0)})
        self.assertEqual(forced, [{0, 1}] * 2)
        self.assertEqual(choices["sum"], (0, 1))
        self.assertEqual(choices["forced"], (-1, -1))
        self.assertEqual(l.truth("ry", "rtr"), ((0, 2), ()))
        self.assertEqual(l.compare((2, 0), l.truth("ry", "rtr")), "CF")
        self.assertEqual(l.choose(["ab"], "rsw", "abst", np.ones((1, 2)))[1], [])

    def test_archives(self):
        layout, _, key = l.material()
        expected = {k: v for k, v in key.items() if layout[k].layer == "M"}
        self.assertEqual(len(expected), 45)
        for side in "cf":
            actual = {}
            for p in (33, 34, 35):
                base = l.f.ROOT / "annotations/gaps2930/answers/wave1"
                (path,) = base.glob(f"{side}*/page{p:03}.edits.tsv")
                for line in path.read_text().splitlines():
                    row, kind, _, raw, *_ = line.split("\t")
                    k = p, int(row[1:])
                    if kind == "formula" and k in expected:
                        self.assertNotIn(k, actual)
                        shape, actual[k] = l.f.mask(raw.strip("$ "))
                        self.assertRegex(shape, r"^□+→□$")
            self.assertEqual(actual, expected)

    def test_sources(self):
        layout, occupied, key = l.material()
        panels = list(l.blocks(layout, occupied))
        photos = l.f.pages()
        for b in panels:
            off = {
                k: v
                for k, v in key.items()
                if not (k[0] == b.page and b.upper[0] <= k[1] <= b.result)
            }
            self.assertEqual(dict(h.sources(b, key, photos, "both")), off)
            self.assertTrue(
                all(
                    photos[p] != photos[b.page]
                    for (p, _), s in h.sources(b, key, photos, "other_photo")
                )
            )
            self.assertTrue(
                all(
                    k < (b.page, b.upper[0])
                    for k, s in h.sources(b, key, photos, "past")
                )
            )
            # No access to any supplier in the target panel during parallel search.
            for i in b.upper:
                masked = {k: s for k, s in key.items() if k != (b.page, i)}
                remaining = [key[b.page, j] for j in b.upper if j != i]
                for agree in (False, True):
                    self.assertEqual(
                        list(h.parallels(b, panels, masked, remaining, agree)),
                        list(h.parallels(b, panels, key, remaining, agree)),
                    )

    def test_deletions(self):
        for scope, expected in {
            "past": (7, 0),
            "both": (5, 0),
            "other_photo": (7, 0),
            "same": (6, 4),
            "agree": (6, 0),
        }.items():
            counts = Counter()
            single = []
            for _, _, group, target, (valid, raw, fixed) in h.tasks(scope):
                counts[group, valid] += 1
                self.assertTrue(fixed.keys() <= raw.keys())
                if group == "natural" and scope == "both":
                    self.assertEqual(fixed, {"abu": [(33, 7)]})
                if group == "link":
                    self.assertEqual(valid, target[-1] in target[:-1])
                    if not valid and len(fixed) == 1:
                        single.append(target in fixed)
            self.assertEqual(
                counts,
                {
                    ("link", False): 19,
                    ("link", True): 11,
                    ("decoy", True): 4,
                    ("natural", False): 1,
                },
            )
            self.assertEqual((single.count(True), single.count(False)), expected)

    def test_photos(self):
        panels, _, points, moving, indices, key = l.inventory()
        self.assertEqual(len({p.photo for p in points}), 3)
        for dx, scores in l.optics(points, moving, indices):
            summary = defaultdict(list)
            for b in panels:
                s = [key[b.page, r] for r in b.upper]
                lower, result = key[b.page, b.lower], key[b.page, b.result]
                votes, pool, _ = l.choose(
                    [v[:-1] for v in s], lower, result, scores[b.address]
                )
                truth = l.truth([v[-1] for v in s], lower[:-1])
                self.assertEqual(
                    sum(l.exact(l.compare(g, truth)) for g in pool),
                    int(b.address != "33.06"),
                )
                if dx == 8 and b.address == "31.29":
                    self.assertEqual(l.show(votes["sum"]), "132")
                    self.assertEqual(l.show(votes["width"]), "134")
                else:
                    self.assertEqual(votes["sum"], votes["width"])
                for name, g in votes.items():
                    summary[name].append(l.compare(g, truth))
            self.assertEqual(summary["sum"], summary["width"])
            for name, expected in {
                "local": (10, 10, 10),
                "injective": (13, 14, 12),
                "sum": (12, 13, 11),
                "recent": (14, 14, 13),
            }.items():
                self.assertEqual(
                    sum(map(l.exact, summary[name])), expected[l.t.SHIFTS.index(dx)]
                )
            if dx == 0:
                self.assertEqual(
                    Counter("".join(summary["injective"])), Counter(C=30, F=1, M=1, S=3)
                )


if __name__ == "__main__":
    unittest.main()
