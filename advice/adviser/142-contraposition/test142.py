"""Test alignment decisions, ties and a full two-photograph replay."""

import unittest
from contextlib import redirect_stdout
from io import StringIO

import numpy as np

import control142 as c
import match142 as m
import score142 as s


class Patterns(unittest.TestCase):
    def setUp(self):
        self.graph = {"a": {"b"}, "c": {"d"}}
        self.pages = dict.fromkeys("abcd", 1)
        self.shapes = {"a": ("-", 2), "b": ("-", 1), "c": ("+", 1), "d": ("+", 2)}

    def test_order_and_signs(self):
        matches, groups = m.matches(self.graph, self.pages, self.shapes)
        self.assertEqual(len(matches), 1)
        self.assertEqual(groups, [(("a", "d"), ("b", "c"))])
        self.assertEqual(
            m.matches(self.graph, self.pages, self.shapes, False), ([], [])
        )
        self.shapes["b"] = ("+", 1)
        self.assertEqual(m.matches(self.graph, self.pages, self.shapes), ([], []))

    def test_page_and_unique_partner(self):
        self.pages.update(c=2, d=2)
        self.assertEqual(m.matches(self.graph, self.pages, self.shapes), ([], []))
        self.pages.update(c=1, d=1, e=1, f=1)
        self.shapes.update(e=("+", 1), f=("+", 2))
        self.graph["e"] = {"f"}
        hits, groups = m.matches(self.graph, self.pages, self.shapes)
        self.assertEqual((len(hits), groups), (2, []))

    def test_tie_and_name_conflict(self):
        groups = m.matches(self.graph, self.pages, self.shapes)[1]
        slots = [(k, i) for k in ("a", "d") for i in range(2)]
        scores = np.array([-3, 1, -4, -1])
        pred = {"a": "-Ab", "d": "+AB"}
        self.assertEqual(m.hidden(pred, groups, slots, scores)[0], pred)
        pred["d"] = "+AP"
        self.assertEqual(m.hidden(pred, groups, slots, -scores), (pred, []))


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = m.t.collect(m.shift.long_lines(3))[0]
        cls.coords, cls.shapes, cls.pages, cls.proofs, cls.groups, cls.links = m.setup(
            cls.d
        )

    def test_search(self):
        d = self.d
        self.assertEqual(d.graph, m.reader.logic132.read()[2])
        self.assertEqual(self.groups, [(("51.12a", "51.12b"), ("51.10", "51.14"))])
        self.assertEqual(len(self.links[0].options), 2)
        candidates, unique = m.matches(d.graph, self.pages, self.shapes, False)
        self.assertFalse(any(s.compatible(p, d) for p in unique))
        matches = [p for _, p in candidates if s.compatible(p, d)]
        self.assertEqual(len(matches), 3)
        self.assertEqual(
            sum(d.y[i] != d.y[j] for p in matches for i, j in m.slots_for(p, d.slots)),
            8,
        )

    def test_constraints(self):
        d = self.d
        out = c.compare(d, self.proofs, self.links, d.scores, d.extra[:, 1])
        self.assertEqual(m.shift.counts(out["local"], d.y, self.proofs), (113, 56, 20))
        for k in ("pair", "clear", "symmetric", "fallback"):
            np.testing.assert_array_equal(out[k], d.y)
            self.assertEqual(c.invalid(out[k], self.proofs), 0)
        # Inverting the evaluation labels cannot drive an update.
        flipped = d._replace(y=1 - d.y)
        links = m.setup(flipped)[-1]
        pred = c.compare(flipped, self.proofs, links, d.scores, d.extra[:, 1])
        np.testing.assert_array_equal(pred["pair"], out["pair"])

    def test_local_fallback(self):
        d = self.d
        out = c.compare(d, self.proofs, self.links, d.scores, np.zeros(len(d.y)))
        self.assertGreater(c.invalid(out["clear"], self.proofs), 0)
        self.assertEqual(c.invalid(out["fallback"], self.proofs), 0)
        for proof in self.proofs:
            ref = "local" if c.invalid(out["clear"], [proof]) else "clear"
            np.testing.assert_array_equal(
                out["fallback"][proof.idx], out[ref][proof.idx]
            )

    def test_tie(self):
        d = self.d
        scores = d.scores[m.t.OPEN].copy()
        a, b = [d.slots.index((k, 1)) for k in ("51.12a", "51.12b")]
        scores[a], scores[b] = 10, -10
        old, new, guard, ties = m.combine(
            scores, self.proofs, self.links, d.extra[:, 1]
        )
        self.assertEqual(ties, 1)
        np.testing.assert_array_equal(old, new)
        np.testing.assert_array_equal(old, guard)
        self.assertEqual((old[a], old[b]), (1, 0))

    def test_contrasts(self):
        d = self.d
        totals = np.zeros(4, int)
        for i, donors, y in s.replacements(d, self.proofs, self.links, self.pages):
            self.assertEqual(c.invalid(y, self.proofs), 0)
            self.assertEqual(len(donors), 2)
            for j in donors:
                z = d.extra[:, 1].copy()
                z[i] = z[j]
                scores = {k: v.copy() for k, v in d.scores.items()}
                for v in scores.values():
                    v[i] = v[j]
                local, pair, guard, _ = m.combine(
                    scores[m.t.OPEN], self.proofs, self.links, z
                )
                sym = c.compare(d, self.proofs, self.links, scores, z)["symmetric"]
                totals += [np.count_nonzero(v != y) for v in (local, pair, guard, sym)]
        np.testing.assert_array_equal(totals, [2, 4, 3, 2])

    def test_hidden(self):
        d = self.d
        with redirect_stdout(StringIO()):
            truth, preds = s.example_scores(d.slots, d.photos, d.scores)
        self.assertEqual(len(truth), 55)
        for pred, n in zip(preds[m.t.OPEN], (42, 45), strict=True):
            paired, _ = m.hidden(pred, self.groups, d.slots, d.scores[m.t.OPEN])
            self.assertEqual(sum(paired[k] == v for k, v in truth.items()), n)


if __name__ == "__main__":
    unittest.main()
