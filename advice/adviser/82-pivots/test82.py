"""Cross-check the finite evaluator, the worker's H71 scores and the new packets."""

import json
import random
import sys
import unittest
from collections import Counter
from itertools import product
from math import factorial

import packet82 as pkt
import pivots82 as p
import trace82
import vision82

sys.path.insert(0, str(p.ROOT / "scripts"))
import cuts81  # noqa: E402
import letter_check as host  # noqa: E402


def direct(t, n):
    """Enumerate one relation at a time using the worker's first-order semantics."""
    domain = range(n)
    sets = [{(i,) for i in domain if m & (1 << i)} for m in range(1 << n)]

    def holds(formula, interp):
        if formula[:2] == ("all", "U"):
            assert formula[2][:2] == ("all", "V")
            return all(
                p.logic.holds(formula[2][2], domain, dict(interp, U=u, V=v), {})
                for u, v in product(sets, repeat=2)
            )
        if formula[0] == "and":
            return holds(formula[1], interp) and holds(formula[2], interp)
        return p.logic.holds(formula, domain, interp, {})

    out = 0
    for m in range(1 << (n * n)):
        relation = {
            (x, y) for x, y in product(domain, repeat=2) if m & (1 << (x * n + y))
        }
        if holds(t, {"Y": relation}):
            out |= 1 << m
    return out


class Check(unittest.TestCase):
    def setUp(self):
        self.rows, self.slots, self.labels = p.evidence()

    def changed(self, sites=()):
        return p.mutate(self.rows, self.slots, sites)

    def test_scan(self):
        self.assertEqual(
            "".join(self.labels.values()),
            "xyxyyx" + "xyxyxxyy" + "xyyxyx" + "xy" + "xyyx",
        )
        for site in self.labels:
            for claim, t in self.changed((site,)).items():
                word = p.scan(t)[1]
                self.assertEqual(
                    [
                        k
                        for k, c in zip(self.slots[claim], word, strict=True)
                        if c != self.labels[k]
                    ],
                    [site] if site in self.slots[claim] else [],
                )

    def test_masks(self):
        for n in (1, 2):
            model = p.Models(n)
            for sites in p.cases(self.labels) + [("07a", "07b")]:
                for claim, t in self.changed(sites).items():
                    self.assertEqual(model.evaluate(t), direct(t, n), (n, sites, claim))

    def test_finite_counts(self):
        for n in range(1, 5):
            model = p.Models(n)
            base = self.changed()
            masks = [model.evaluate(base[k]) for k in p.CLAIMS]
            self.assertEqual(
                [i.bit_count() for i in masks], [factorial(n), 0, factorial(n)]
            )
            self.assertEqual(masks[0], masks[2])
            self.assertEqual(
                model.evaluate(self.changed(("03a",))["L64"]).bit_count(),
                [1, 3, 19, 219][n - 1],
            )

    def test_local(self):
        base = trace82.trace(self.changed())

        def flagged(sites):
            return (
                trace82.mismatch(base, trace82.trace(self.changed(sites))) is not None
            )

        self.assertEqual({s for s in self.labels if not flagged((s,))}, set(p.NEUTRAL))
        neutral_pairs = {
            sites
            for sites in p.cases(self.labels)
            if len(sites) == 2 and not flagged(sites)
        }
        self.assertEqual(
            neutral_pairs,
            {("05e", "05f"), ("05e", "05g"), ("05f", "05h"), ("05g", "05h")},
        )
        self.assertTrue(flagged(("07a", "07b")))

    def test_h71_archive(self):
        folder = pkt.H71.parent
        archive = json.loads((folder / "key.json").read_text())
        truth = json.loads((folder / "score.json").read_text())
        shown, hidden, asked = host.split_places(
            json.loads(pkt.H71.read_text())["places"]
        )
        self.assertEqual([len(shown), len(hidden), len(asked)], [10, 7, 8])
        for judge in ("opus", "sonnet"):
            entries = sorted(hidden + asked, key=lambda t: (t["row"], t["role"]))
            random.Random(f"{archive['seed']}:{judge}").shuffle(entries)
            key = {
                str(i): [f"r{t['row']} {t['role']}", t.get("label")]
                for i, t in enumerate(entries, 1)
            }
            self.assertEqual(key, archive["judges"][judge])
            records = [
                line.split("\t")
                for line in (folder / f"answers_{judge}.tsv").read_text().splitlines()
            ]
            replies = {str(int(a)): b for a, b, _, _ in records}
            self.assertEqual(len(records), len(replies))
            self.assertEqual(set(replies), set(key))
            self.assertEqual(sum(c == replies[i] for i, (_, c) in key.items() if c), 7)
            proposed = {name: replies[i] for i, (name, c) in key.items() if not c}
            self.assertEqual(proposed, truth[judge]["asked"])
            for r in (14, 15):
                self.assertEqual("".join(proposed[f"r{r} {j}"] for j in "abcd"), "xyxy")

    def test_crossing_sources(self):
        # A two-cycle and U={0}. Both x values witness the original crossing.
        # A directed reading still works, but only from one x.
        self.assertEqual(set(cuts81.inputs().values()), {"xyxy"})

        def sources(code):
            return tuple(x for x in (0, 1) if cuts81.crossing(code, x == 0, 1 - x == 0))

        self.assertEqual(
            Counter(sources(s) for s in cuts81.CODES),
            {(0, 1): 2, (0,): 5, (1,): 5, (): 4},
        )
        self.assertEqual(sources("xyxy"), (0, 1))
        self.assertEqual(sources("xyxx"), (0,))

    def test_packets(self):
        places = list(pkt.places())
        for group in "AB":
            shown, hidden, asked = host.split_places(
                [t for g, t in places if group in g]
            )
            self.assertEqual(len(asked), 13)
            self.assertEqual(Counter(t["label"] for t in hidden), {"x": 4, "y": 4})
            self.assertEqual(
                pkt.overlap(shown + hidden + asked, 64), pkt.overlap(shown, 64)
            )
        refs, queries, _ = vision82.design()
        self.assertEqual(len(queries), 42)
        self.assertEqual(Counter(c for x, y, c in refs.values()), {"x": 7, "y": 3})
        self.assertEqual(set(self.labels), {k for k in queries if "binder" not in k})
        for _, t in places:
            self.assertTrue(32 <= t["u"] <= 1995 - 32 and 45 <= t["v"] <= 2800 - 75)


if __name__ == "__main__":
    unittest.main()
