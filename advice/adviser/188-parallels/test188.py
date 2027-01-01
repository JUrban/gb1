"""Checks on disjoint boxes, anonymous matching and learning names."""

import unittest
from itertools import permutations, product

import numpy as np

import labels188 as lab
import parallel188 as p

inv = p.inv


def features(im):
    return np.stack([inv.loc.n.c.t.s.r.descriptor(im, k) for k in (False, True)])


def cost(a, b):
    """Mean squared distance to unit descriptors, divided by two."""
    return ((a - b) ** 2).sum() / 4


def direct(names, d):
    """Choose each digit by minimizing mean distance within the proposed class."""
    result = []
    for j in range(d.shape[-1]):
        guess = ""
        for s in range(2):
            loss = [
                np.mean([d[s, k, j] for k, n in enumerate(names) if n[s] == digit])
                for digit in "12"
            ]
            guess += "12"[np.argmin(loss)] if abs(loss[0] - loss[1]) > 1e-10 else "?"
        result.append(guess)
    return result


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boxes, cls.cuts, cls.one, cls.twos = inv.loc.inputs()
        cls.q, cls.t, cls.rest = p.inventory(cls.boxes)
        cls.ids = cls.t + cls.rest
        cls.v = {}
        for cut in inv.CUTS:
            cls.v[cut] = {
                i: [features(m) for m in pair.get(cut, pair[0])]
                for i, pair in enumerate(cls.cuts)
            }

    def test_sources(self):
        self.assertEqual(
            [self.boxes[i].bounds[0] for i in self.q[83] + self.q[86]],
            [1286, 1491, 1771, 334, 605, 918],
        )
        self.assertEqual(
            [len(self.t), len(self.rest), len(set(self.ids + self.q[83] + self.q[86]))],
            [8, 9, 23],
        )
        for i, j in product(self.q[83] + self.q[86], self.ids):
            b, c = self.boxes[i], self.boxes[j]
            if b.page == c.page:
                x, y, u, v = b.bounds
                l, t, r, h = c.bounds
                self.assertTrue(u <= l or r <= x or v <= t or h <= y)
        self.assertEqual(
            len({inv.loc.ink.f.pages()[i] for i in (35, 40, 83, 86, 93)}), 5
        )

    def test_distances(self):
        for cut, v in self.v.items():
            readings = p.readings(self.boxes, self.cuts, self.one, self.twos, cut)
            for k, ids in enumerate(self.q.values(), 1):
                d = np.array(
                    [
                        [[cost(v[i][s], v[j][s]) for j in self.ids] for i in ids]
                        for s in range(2)
                    ]
                )
                np.testing.assert_allclose(
                    1 - d,
                    p.similarities(self.cuts, cut, ids, self.ids),
                    rtol=0,
                    atol=1e-12,
                )
                for names in lab.NAMES:
                    self.assertEqual(direct(names, d), p.name(1 - d, names))
                labels = [self.boxes[i].label for i in ids]
                self.assertEqual(direct(labels, d), [readings[j][k] for j in self.ids])
            for i in self.ids:
                result = "".join(
                    "12"[
                        np.argmin(
                            [
                                cost(side, features(m))
                                for m in (self.one, self.twos[inv.loc.FIXED])
                            ]
                        )
                    ]
                    for side in v[i]
                )
                self.assertEqual(result, readings[i][0])

    def test_shuffles(self):
        for local in (True, False):
            for case, (_, _, x, actual, _) in p.link_trials(
                self.boxes, self.cuts, 0, local
            ).items():
                if case.slot is not None:
                    continue
                for q, t in product(permutations(range(3)), permutations(range(4))):
                    got = p.links(x[list(q)][:, list(t)])
                    mapping = np.array([*t, -1])
                    np.testing.assert_array_equal(mapping[got], actual[:, list(q)])

    def test_trials(self):
        for cut, local in product(inv.CUTS, (True, False)):
            trials = p.link_trials(self.boxes, self.cuts, cut, local)
            self.assertEqual(len(trials), 34)
            absent = 0
            for c, (queries, targets, x, g, summary) in trials.items():
                self.assertEqual(list(targets), [inv.LABELS[j] for j in c.truth])
                a = x.argmax(1)
                b = [j if x[:, j].argmax() == k else -1 for k, j in enumerate(a)]
                order = max(
                    permutations(range(4)),
                    key=lambda r: sum(x[k, r[k]] for k in range(3)),
                )
                np.testing.assert_array_equal(g, [a, b, order[:3]])
                expected = np.zeros((3, 6), dtype=int)
                for k, label in enumerate(queries):
                    matches = [i for i, y in enumerate(targets) if label == y]
                    absent += not matches
                    for method, choice in enumerate(g[:, k]):
                        row = expected[method]
                        row[5] += bool(set(matches) - {c.slot})
                        if not matches:
                            row[3] += choice >= 0
                        elif choice < 0:
                            row[2] += 1
                        elif choice in matches:
                            row[0] += 1
                            row[4] += choice != c.slot
                        else:
                            row[1] += 1
                np.testing.assert_array_equal(summary, expected)
            self.assertEqual(absent, 18)

    def test_labeling(self):
        for cut, v in self.v.items():
            for page, ids in self.q.items():
                sizes, table = lab.transfer(self.boxes, self.cuts, cut, page)
                self.assertEqual(sizes, [4, 6 if page == 83 else 1, 2])
                for key, mask in self.twos.items():
                    refs = {"1": features(self.one), "2": features(mask)}
                    costs = {
                        names: sum(
                            cost(v[i][s], refs[n[s]])
                            for i, n in zip(ids, names, strict=True)
                            for s in range(2)
                        )
                        for names in lab.NAMES
                    }
                    options = [None, *[(i, self.boxes[i].label) for i in ids]]
                    for hint in options:
                        candidates = [
                            r
                            for r in costs
                            if hint is None or r[ids.index(hint[0])] == hint[1]
                        ]
                        expect = min(candidates, key=costs.get)
                        actual = lab.ranked(
                            self.cuts, ids, self.one, {key: mask}, cut, hint
                        )
                        self.assertEqual(actual[key], expect)
                for names in lab.NAMES:
                    hits = [0, 0, 0]
                    for j in self.ids:
                        if self.boxes[j].page == page:
                            continue
                        d = np.array(
                            [[[cost(v[i][s], v[j][s])] for i in ids] for s in range(2)]
                        )
                        group = 2 if self.boxes[j].page == 93 else int(j in self.rest)
                        hits[group] += direct(names, d)[0] == self.boxes[j].label
                    np.testing.assert_array_equal(hits, table[names])

    def test_reference_crop(self):
        (i,) = [i for i in self.rest if self.boxes[i].bounds[0] == 874]
        q = self.q[83]
        for k in inv.CUTS:
            np.testing.assert_array_equal(self.cuts[i][k][1], self.cuts[i][0][1])
        self.assertEqual(
            [np.count_nonzero(self.cuts[q[0]][k][1]) for k in (0, "parts")], [500, 537]
        )
        labels = [self.boxes[j].label for j in q]
        for cut, expected in ((0, "22"), ("parts", "21")):
            vals = p.similarities(self.cuts, cut, q, [i], target_cut=0)
            self.assertEqual(p.name(vals, labels), [expected])
            hybrid = self.cuts.copy()
            # Change only the right half of 11. Recutting the entire trio
            # also changes the left half of 12, irrelevant to this stroke.
            hybrid[q[0]] = {0: (self.cuts[q[0]][0][0], self.cuts[q[0]][cut][1])}
            single = p.similarities(hybrid, 0, q, [i])
            np.testing.assert_allclose(single[1], vals[1], atol=1e-12)
            self.assertEqual(p.name(single, labels), [expected])
            others = self.cuts.copy()
            others[q[0]] = {0: self.cuts[q[0]][0]}
            self.assertEqual(
                p.name(p.similarities(others, cut, q, [i], target_cut=0), labels),
                ["22"],
            )

    def test_ties(self):
        self.assertIsNone(lab.assign(np.zeros((3, 3))))
        np.testing.assert_array_equal(p.links(np.ones((3, 4))), np.full((3, 3), -1))
        matrix = np.eye(3, 4)
        matrix[2, 3] = 1 + 1e-11
        np.testing.assert_array_equal(p.links(matrix), [[0, 1, -1]] * 3)
        self.assertEqual(p.name(np.ones((2, 3, 1)), lab.NAMES[0]), ["??"])


if __name__ == "__main__":
    unittest.main()
