"""Small independent checks and a replay on the study 143 photographs."""

import unittest
from itertools import permutations
from random import Random

import numpy as np

import letters143 as r
import robust143 as robustness
import score143 as scoring
import stream143 as s


class Rules(unittest.TestCase):
    def test_self_exclusion(self):
        sim = np.array([[10, 6, 6], [6, 10, 1], [6, 1, 10]])
        base = np.array([9, 1, 3])
        self.assertEqual(r.select(base, sim), {"recurring": 0, "unfamiliar": 1})
        np.fill_diagonal(sim, 0)
        self.assertEqual(r.select(base, sim), {"recurring": 0, "unfamiliar": 1})

    def test_ties_and_disjoint(self):
        sim = np.ones((5, 5), int)
        ids = np.arange(3)
        labels = np.array(["A", "B"])
        with self.assertRaises(ValueError):
            r.prepare(sim, ids, np.arange(2), labels)
        trial = r.prepare(sim, ids, np.array([3, 4]), labels)
        self.assertEqual(r.teach(trial, 0, "B").tolist(), ["A"] * 3)
        trial = trial._replace(requests={"recurring": 0, "unfamiliar": 2})
        rows = np.array([4, 4, 5])
        self.assertEqual(r.recipients(trial, rows).tolist(), [False, True, False])
        self.assertFalse(r.recipients(trial, rows, True).any())

    def test_exact_shuffle(self):
        base = np.array([0, 2, 2, 3])
        sim = np.array([1, 2, 3, 4])
        old = np.array([True, False, False, True])
        new = np.array([False, True, True, True])
        expected = np.mean(
            [
                np.where(np.array(p) > base, new, old).sum() - old.sum()
                for p in permutations(sim)
            ]
        )
        self.assertAlmostEqual(r.shuffled_net(base, sim, old, new), expected)

    def test_random_archive(self):
        sim = np.arange(36).reshape(6, 6)
        y = np.array(list("abcdef"))
        order = [np.arange(3), np.arange(3, 6)]
        q, results = robustness.uniform(sim, y, order, Random(1))
        self.assertEqual(results[0].tolist(), [y[q[0]]] * 3 + [y[q[1]]] * 3)
        self.assertEqual(results[1].tolist(), [y[q[1]]] * 6)


class Photos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sites, cls.y = r.inventory()
        x = r.crops(cls.sites)
        cls.sim = r.optical.similarity(x, x)
        cls.order = s.indexed(cls.sites)

    def test_panel(self):
        self.assertEqual(
            (len(self.y), len(self.order), len(set(self.y))), (246, 16, 24)
        )
        self.assertFalse({x.page for x in self.sites} & (r.RESERVED | {24}))
        np.testing.assert_array_equal(self.sim, self.sim.T)
        np.testing.assert_array_equal(np.diag(self.sim), r.optical.reader.SCALE)
        self.assertEqual(
            np.count_nonzero(s.alternatives(self.sites, self.y) != self.y), 5
        )

    def test_paired(self):
        for full, cross, expected in [
            (False, False, (3214, 675, 582, 304)),
            (False, True, (1793, 397, 369, 177)),
            (True, False, (214, 138, 8, 4)),
            (True, True, (110, 75, 2, 0)),
        ]:
            c, _ = scoring.summarize(self.sites, self.y, self.sim, full, cross)
            self.assertEqual(
                (c["sites"], c["old"], c["recurring", "net"], c["unfamiliar", "net"]),
                expected,
            )

    def test_sequential(self):
        d = s.compare(self.sim, self.y, self.order)
        self.assertEqual(
            [d[p]["scores"] for p in s.POLICIES], [[57, 93, 110], [46, 61, 86]]
        )
        for p in s.POLICIES:
            queries, before, after, final = s.pass_once(self.sim, self.y, self.order, p)
            # Changing every unqueried label cannot change any prediction.
            y = np.full_like(self.y, "?")
            y[queries] = self.y[queries]
            replay = s.pass_once(self.sim, y, self.order, p)
            for x1, x2 in zip((queries, before, after, final), replay, strict=True):
                np.testing.assert_array_equal(x1, x2)
            self.assertEqual(len(set(queries)), 16)
            self.assertEqual(d[p]["n"], 215)
            self.assertFalse(any(before[self.order[0]]))

    def test_reinspection(self):
        events = robustness.transfers(self.sites, self.y, self.sim)
        self.assertEqual(sum(v for key, v in events.items() if key[0] == "fix"), 24)
        self.assertEqual(sum(v for key, v in events.items() if key[0] == "harm"), 7)
        self.assertEqual(events["fix", 29, 22, "A", "new"], 10)
        rows = list(robustness.deletions(self.sites, self.y, self.sim))
        self.assertEqual(len(rows), 16)
        self.assertEqual(min(int(d[-1]) for _, _, d in rows), 6)

    def test_sequential_against_loop(self):
        for p in s.POLICIES:
            qs, _, after, later = s.pass_once(self.sim, self.y, self.order, p)
            history = []
            for ids, q in zip(self.order, qs, strict=True):
                self.assertIn(q, ids)

                def best(i, bank):
                    return max((int(self.sim[i, j]) for j in bank), default=0)

                if history and p == "unfamiliar":
                    expected = min(ids, key=lambda i: best(i, history))
                else:
                    expected = max(
                        ids,
                        key=lambda j: sum(
                            max(0, int(self.sim[i, j]) - best(i, history))
                            for i in ids
                            if i != j
                        ),
                    )
                self.assertEqual(q, expected)
                history.append(q)
                for i in ids:
                    for bank, pred in [(history, after), (qs, later)]:
                        self.assertEqual(
                            pred[i], self.y[max(bank, key=lambda j: self.sim[i, j])]
                        )


if __name__ == "__main__":
    unittest.main()
