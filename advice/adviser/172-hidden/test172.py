"""Cross-check the logical support, image exclusions and denominator trial."""

import unittest
from collections import Counter
from itertools import product

import cv2
import numpy as np

import bottom172 as b
import first172 as f
import hidden172 as x
import reopen172 as r

# isort: split
import test158

h, m, q = x.h, x.m, x.q


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cv2.setNumThreads(1)
        cls.pages = b.o.a.images()
        cls.bank = m.a.galleries(cls.pages[1], False)

    def test_logic(self):
        # Independent forward chaining across all 7^4 possibilities.
        expected = set()
        row = h.KEY.copy()
        for choice in product(range(1, 8), repeat=4):
            row[[11, 12, 17, 20]] = choice
            if test158.valid(h.t.rules(row), 8):
                expected.add(tuple(row))
        self.assertEqual(len(expected), 16)
        counts = {"strict": 1, "order": 2, "exception": 6, "proof": 16}
        for name, rows in x.completions():
            self.assertEqual(len(rows), counts[name])
            self.assertTrue(set(map(tuple, rows)) <= expected)
            if name == "proof":
                self.assertSetEqual(set(map(tuple, rows)), expected)
                self.assertEqual(
                    x.pair_set(rows[:, x.PAIR]),
                    {(i, 2) for i in range(4, 8)} | {(2, i) for i in range(4, 8)},
                )

    def test_mask(self):
        self.assertEqual(set(x.VISIBLE), set(range(24)) - {11, 12, 17, 20})
        page = self.pages[2]
        blank = page.copy()
        for j in np.r_[x.HIDDEN, x.HIDDEN + 24]:
            l, t, u, v = m.boxes()[j]
            blank[t - 2 : v + 2, l - 2 : u + 2] = 0
        for sh in b.s.SHIFTS:
            expected = m.views(page, self.bank, sh, False)[1][x.VISIBLE]
            np.testing.assert_allclose(
                x.scores(blank, self.bank, sh), expected, atol=1e-12, rtol=0
            )

    def test_all_proof_pairs(self):
        # Directly evaluate all 1,854,720 placements of the relevant factor.
        (left, _), (slots, rows) = q.c.factors()
        self.assertFalse(set(x.PAIR) & set(left))
        self.assertEqual(len(rows), 1854720)
        visible = x.scores(self.pages[2], self.bank, (0, 0))
        ink = np.zeros((24, 7, 3))
        ink[x.VISIBLE] = visible[:, :, [0, 35, 71]]
        pairs = rows[:, [list(slots).index(j) for j in x.PAIR]]
        for k, got in enumerate(x.proof(ink)):
            score = sum(
                ink[j, values - 1, k] for j, values in zip(slots, rows.T, strict=True)
            )
            self.assertEqual(got, set(map(tuple, pairs[score >= score.max() - q.TOL])))

    def test_sets(self):
        pages = {39: self.pages[1], 40: self.pages[2]}
        sets = x.run(pages)
        exact = dict(x.completions())
        for name, n in [
            ("strict", 1800),
            ("order", 1210),
            ("exception", 1168),
            ("proof", 1491),
        ]:
            self.assertEqual(sum(sets[name].values()), 1800)
            full = x.pair_set(exact[name][:, x.PAIR])
            self.assertEqual(sets[name][full], n)
        counts = r.trace(pages)
        for name in ("order", "exception"):
            for size in (1, 2, 5):
                self.assertEqual(
                    sum(
                        v
                        for (model, k, _, _), v in counts.items()
                        if (model, k) == (name, size)
                    ),
                    sum(v for pairs, v in sets[name].items() if len(pairs) == size),
                )
        proof = x.pair_set(exact["proof"][:, x.PAIR])
        self.assertTrue(all(pairs == proof for _, _, _, pairs in counts))

    def test_one_digit(self):
        pairs = x.pair_set(dict(x.completions())["proof"][:, x.PAIR])
        self.assertEqual(f.rivals(pairs), [5, 1, 5, 5])
        self.assertEqual({p for p in pairs if m.f.DENS[p[0]] == 2}, {(4, 2)})
        for j in (0, 1):
            self.assertFalse(x.safe({p for p in pairs if m.f.DENS[p[j]] != 8}))
        self.assertTrue(x.safe({p for p in pairs if all(m.f.DENS[i] != 8 for i in p)}))
        calls = f.read(self.pages[0], self.pages[2])
        positives = Counter()
        for j, words in calls.items():
            positives[int(h.KEY[j])] += int((words == 2).sum())
        self.assertEqual(positives, Counter({4: 120}))

    def test_trials(self):
        cases = []
        for batch in b.trials():
            for i, j, rev, ids in batch:
                cases.append((i, j, rev))
                self.assertEqual(tuple(ids[x.PAIR]), (j, i) if rev else (i, j))
                self.assertEqual(tuple(ids[[17, 20]]), (17, 20))
                np.testing.assert_array_equal(h.KEY[ids[h.REST]], h.KEY[h.REST])
                self.assertTrue(test158.valid(h.t.rules(h.KEY[ids]), 8))
        self.assertCountEqual(cases, product(h.QUARTERS, b.DONORS, (False, True)))
        self.assertEqual(len(cases), 130)
        self.assertTrue(set(b.SLOTS) <= set(m.CLEAR))

    def test_screen(self):
        p35, _, p40 = self.pages
        refs = [b.s.x.tight(p35, b.s.x.r.boxes()[i], (0, 0)) for i in (1, 3, 7)]
        results, answers = b.run(*self.pages)
        old = b.o.votes(p35, p40)
        boxes = m.boxes()
        for (j, sh), (top, allow) in answers.items():
            if (j, sh) in old:
                self.assertEqual(top, all(old[j, w] == 1 for w in b.o.windows(sh)))
            crop = b.s.views(p40, boxes[j + 24], sh)[0][1]
            views = []
            for keep in (False, True):
                v = b.s.r.descriptor(crop, keep)
                distances = [
                    np.linalg.norm(v - b.s.r.descriptor(im, keep)) ** 2 for im in refs
                ]
                views.append(min(distances[:2]) + 2 * q.TOL < distances[2])
            self.assertEqual(allow, all(views))
        replay = sum(
            v for (_, j, rev), v in results.items() if not rev and h.KEY[j] == 6
        )
        self.assertEqual(replay[2:].tolist(), [22676, 312, 312])
        for (i, j, rev), v in results.items():
            self.assertTrue(0 <= v[4] <= v[3] <= v[2] <= 1800)
            if rev and h.KEY[j] == 4:
                self.assertEqual(v[3], 1800)
            if h.KEY[j] in (5, 7):
                self.assertEqual(v[4], 0)


if __name__ == "__main__":
    unittest.main()
