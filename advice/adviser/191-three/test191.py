"""Independent distance replay, control exclusions, and withheld-label checks."""

import unittest
from itertools import combinations, product

import numpy as np

import absence191 as a
import three191 as t


def feature(mask):
    return t.loc.n.c.t.s.r.vector(mask)


def distance(xs, ys):
    return ((np.array(xs)[:, None] - np.array(ys)[None, :]) ** 2).sum(axis=2) / 2


def roles(values, row):
    return np.stack(
        [
            values[[4] if row == 5 else [0, 4]].mean(0),
            values[[1, 2]].mean(0),
            values[[3, 5]].mean(0),
        ]
    )


def rank(cost, names, counts=(0, 0, 0)):
    # First minimize claims of 3 in the contrast passage, then reference distance.
    options = []
    for name in names:
        loss = sum(cost[name.index(d), j] for j, d in enumerate("12"))
        options.append((counts[name.index("3")], loss, name))
    return min(options)[-1]


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = t.inputs()
        cls.boxes, cls.cuts, one, twos, three = cls.data
        cls.refs = list(map(feature, [one, twos[t.loc.FIXED], three]))
        cls.bank = {
            cut: [[feature(x) for x in p.get(cut, p[0])] for p in cls.cuts]
            for cut in t.CUTS
        }

    def masks(self, ids, cut):
        return [v for i in ids for v in self.bank[cut][i]]

    def test_cases(self):
        for row in (4, 5):
            src = set(t.group(self.boxes, row))
            panels, scored = a.split(self.boxes, row)
            self.assertEqual(list(map(len, panels.values())), [7, 4, 2])
            combined = set().union(*panels.values())
            self.assertEqual(len(combined), 13)
            self.assertTrue(combined.isdisjoint(scored))
            self.assertEqual(len(scored), 12)
            ids = t.targets(self.boxes, row)
            self.assertEqual(set(ids), set(scored) | combined)
            self.assertTrue(src.isdisjoint(ids))
            self.assertEqual(len(set(ids)), 25)
            self.assertEqual(
                [self.boxes[i].row for i in scored[4:]], [2, 3, 3, 9, 9, 9, 22, 22]
            )
            perfect = np.array([list(map(int, self.boxes[i].label)) for i in ids])
            self.assertEqual(
                t.correct(self.boxes, ids, perfect),
                (24 if row == 4 else 25, 3, 0, 21, 1),
            )
            self.assertEqual(t.correct(self.boxes, ids, perfect * 0 + 3).false, 42)

    def test_naming(self):
        for row, cut in product((4, 5, 9), t.CUTS):
            source = self.masks(t.group(self.boxes, row), cut)
            cost = roles(distance(source, self.refs), row)
            _, _, _, names, full, free = t.setup(self.data, row, cut)
            self.assertEqual(names[t.loc.FIXED][0], rank(cost, t.PERMS))
            for table, answer in [(t.PERMS, full), (t.ALL, free)]:
                results = sorted(
                    (sum(cost[k, int(d) - 1] for k, d in enumerate(n)), n)
                    for n in table
                )
                self.assertEqual(results[0][1], answer[0])
                self.assertAlmostEqual(results[1][0] - results[0][0], answer[1])

    def test_transfer(self):
        for row, sc, tc in product((4, 5), t.CUTS, t.CUTS):
            ids, scores, _, _, _ = t.run(self.data, row, sc, tc)
            source = self.masks(t.group(self.boxes, row), sc)
            query = self.masks(ids, tc)
            cost = roles(distance(source, self.refs), row)
            name = rank(cost, t.PERMS)
            direct = distance(query, self.refs)
            sim = distance(query, source)
            np.testing.assert_allclose(1 - direct, scores["direct"], atol=1e-12)
            for method in ("pool", "position", "add3", "given"):
                n = {4: "123", 5: "132"}[row] if method == "given" else name
                complete = n[0] + n[1] + n[1] + n[2] + n[0] + n[2]
                check = np.empty_like(direct)
                for k, d in enumerate("123"):
                    indices = [
                        i for i, x in enumerate(complete) if x == d and (i or row != 5)
                    ]
                    for j in range(len(query)):
                        use = indices
                        if method == "position":
                            use = [i for i in indices if i % 2 == j % 2] or indices
                        check[j, k] = (
                            direct[j, k]
                            if method == "add3" and k < 2
                            else sim[j, use].mean()
                        )
                np.testing.assert_allclose(1 - check, scores[method], atol=1e-12)

    def test_absence(self):
        for row, cut in product((4, 5, 9), t.CUTS):
            panels, _ = a.split(self.boxes, row)
            source = self.masks(t.group(self.boxes, row), cut)
            cost = roles(distance(source, self.refs), row)
            ids, r, ref, _, votes, choices, preds = a.run(self.data, row, cut)
            for key, indices in panels.items():
                nearest = roles(distance(source, self.masks(indices, cut)), row).argmin(
                    0
                )
                onehot = np.eye(3, dtype=int)[nearest].reshape(-1, 2, 3)
                np.testing.assert_array_equal(onehot, votes[key])
                self.assertEqual(
                    choices[key][1], rank(cost, t.PERMS, onehot.sum((0, 1)))
                )
                if key == "83.09" and cut == 0:
                    for k in range(1, 8):
                        for ix in combinations(range(7), k):
                            want = rank(cost, t.PERMS, onehot[list(ix)].sum((0, 1)))
                            self.assertEqual(
                                a.decide(votes[key][list(ix)], ref, r)[1], want
                            )
            if ids:
                nearest = roles(distance(source, self.masks(ids, cut)), row).argmin(0)
                for n, calls in preds.items():
                    np.testing.assert_array_equal(
                        calls.ravel(), [int(n[i]) for i in nearest]
                    )

    def test_no_answers(self):
        hidden = [b._replace(label="?") for b in self.boxes]
        i = t.group(self.boxes, 5)[0]
        cuts = list(self.cuts)
        cuts[i] = {k: (None, p[1]) for k, p in cuts[i].items()}
        one, twos = self.data[2:4]
        blank = (hidden, cuts, one, {t.loc.FIXED: twos[t.loc.FIXED]}, None)
        for split in t.CUTS:
            orig = a.run(self.data, 5, split)
            masked = a.run(blank, 5, split)
            self.assertEqual(orig[3], masked[3])
            self.assertEqual(orig[5], masked[5])
            for n in t.PERMS:
                np.testing.assert_array_equal(orig[6][n], masked[6][n])

    def test_ties(self):
        self.assertIsNone(t.assign(np.ones((6, 2)), t.ROLES)[0])
        self.assertFalse(a.preferences(np.ones((2, 6)), t.ROLES).any())
        np.testing.assert_array_equal(t.predict(np.ones((2, 3))), [[0, 0]])


if __name__ == "__main__":
    unittest.main()
