"""Check the readings, the complete candidate space and the simulated controls."""

import unittest
from itertools import combinations

import numpy as np

import controls159 as c
import lists159 as l
import read159 as r


class Logic(unittest.TestCase):
    def test_lists(self):
        self.assertEqual(
            l.reference(), ((1, 5, 6, 9, 10), (2, 7, 8, 9), (3, 5, 6), (4, 11))
        )
        self.assertEqual(sum(len(l.lists(i)) for i in r.ROWS), 1012)
        self.assertEqual(sum(1 for _ in l.models()), 2048)
        for i in r.ROWS:
            bad = [m for _, m in l.falsifiers(i)]
            # Includes duplicate-index selections after reducing to sets.
            for n in range(l.LENGTHS[i] + 1):
                for seq in combinations(l.INDICES, n):
                    works = not any(m.issuperset(seq) for m in bad)
                    self.assertEqual(works, l.derive(i, seq))
                    self.assertEqual(works, seq == l.support(i))

    def test_written_repair(self):
        seq = l.reference()[1]
        edits = [
            seq[:i] + (a,) + seq[i + 1 :] for i in range(len(seq)) for a in l.INDICES
        ]
        self.assertEqual([x for x in edits if l.derive(1, x)], [(2, 7, 8, 6)])
        self.assertNotIn(seq, l.menu(1, "position"))
        self.assertIn(seq, l.menu(1, "set"))

    def test_neighborhoods(self):
        s = np.random.default_rng(159).normal(size=(14, 11))
        for mode, n in [("set", 101), ("position", 46)]:
            pool = {c.BASE}
            for i, required in enumerate(c.BASE):
                for j, k in enumerate(required):
                    for add in set(l.INDICES) - set(required):
                        alt = required[:j] + (add,) + required[j + 1 :]
                        if mode == "set" or tuple(sorted(alt)) == alt:
                            pool.add(
                                c.BASE[:i] + (tuple(sorted(alt)),) + c.BASE[i + 1 :]
                            )
            ranked = r.proposals(s, mode)
            self.assertEqual(len(ranked), n)
            self.assertEqual({x for _, x in ranked}, pool)

            def val(x):
                return sum(s[p, v - 1] for p, v in enumerate(sum(x, ())))

            for gain, x in ranked:
                self.assertAlmostEqual(gain, val(x) - val(c.BASE))
            self.assertEqual(r.predict(s, mode), max(pool, key=val))

    def test_donors(self):
        labels = np.array(sum(l.reference(), ()))
        for ids in c.controls(np.arange(14)):
            self.assertNotIn(8, ids)
            self.assertEqual(tuple(labels[ids]), c.ORDER)
            all_cases = set()
            for i, xs, variant in c.changed(ids):
                expected = c.BASE[:i] + (xs,) + c.BASE[i + 1 :]
                self.assertEqual(tuple(labels[variant]), sum(expected, ()))
                self.assertNotIn(8, variant)
                all_cases.add((i, xs))
            self.assertEqual(len(all_cases), 100)


class Reading(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.im = r.mask()
        cls.key = l.reference()

    def test_scores(self):
        for keep, expected in [
            (False, [9, 12, 12, 11, 10, 14]),
            (True, [9, 12, 13, 11, 10, 14]),
        ]:
            s = r.scores(self.im, keep)
            self.assertEqual(s.shape, (14, 11))
            self.assertTrue(np.isfinite(s).all())
            self.assertEqual(
                [r.grade(r.predict(s, mode), self.key)[0] for mode in r.METHODS],
                expected,
            )
            self.assertEqual(r.predict(s, "position")[3], (4, 10))
            self.assertEqual(r.predict(s, "increasing")[1], self.key[1])

    def test_shifts(self):
        for keep, swaps in [(False, 16), (True, 21)]:
            got = 0
            for shift in r.SHIFTS:
                s = r.scores(self.im, keep, shift)
                self.assertEqual(s[8].argmax() + 1, 9)
                self.assertEqual(r.winners(s, "set"), (self.key,))
                self.assertEqual(c.verdict(s), (1, (2, 7, 8, 9), 3))
                hidden = r.winners(r.hide(s, 8), "set")
                self.assertEqual(
                    [x[1] for x in hidden], [(2, 7, 8, j) for j in (9, 10, 11)]
                )
                got += r.winners(r.swapped(s), "set") == (self.key,)
                for intact in c.controls(s):
                    row, _, n = c.verdict(intact)
                    self.assertIn(row, (0, 3))
                    self.assertEqual(n, 1)
            self.assertEqual(got, swaps)

    def test_stress(self):
        for keep, totals in [
            (False, [86, 63, 56, 56, 41]),
            (True, [82, 62, 54, 54, 43]),
        ]:
            trials = c.audit(r.scores(self.im, keep))
            self.assertEqual([len(trials[i]) for i in range(1, 6)], [45, 26, 20, 8, 1])
            np.testing.assert_allclose(
                np.vstack([v for runs in trials.values() for v in runs]).sum(axis=0),
                totals,
            )


if __name__ == "__main__":
    unittest.main()
