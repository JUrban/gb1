"""Check the ink comparisons, perturbations, proposal counts and shifted controls."""

import unittest
from collections import Counter
from itertools import product

import cv2
import numpy as np

import offset171 as o
import stability171 as z
import top171 as a

s, h, m = a.s, a.h, a.m


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cv2.setNumThreads(1)
        cls.pages = a.images()
        cls.bank = m.a.galleries(cls.pages[1], False)

    def test_trials(self):
        seen = Counter()
        for batch in a.cases():
            for name, i, j, ids in batch:
                self.assertEqual(tuple(ids[[17, 20]]), (17, 20))
                self.assertIn(i, m.CLEAR)
                self.assertIn(j, m.CLEAR)
                self.assertEqual(
                    tuple(ids[11:13]), (j, i) if name == "reverse" else (i, j)
                )
                key = h.KEY.copy()
                key[11:13] = {"intact": (2, 4), "reverse": (4, 2), "replace": (2, 6)}[
                    name
                ]
                np.testing.assert_array_equal(h.KEY[ids], key)
                self.assertTrue(h.t.valid(key))
                seen[name, i, j] += 1
        expected = list(product(("intact", "reverse"), h.QUARTERS, h.HALVES))
        expected.extend(product(("replace",), h.QUARTERS, [5, 6, 21]))
        self.assertEqual(seen, Counter(expected))

    def test_decisions(self):
        for i, j in product((0, 1, 3), repeat=2):
            expected = -1 if 3 in (i, j) else int(i == j == 1)
            self.assertEqual(a.decide(i, j), expected)
        tied = (lambda mask, keep: np.array([1.0]), [np.zeros((1, 1))] * 2)
        self.assertEqual(a.read([None], tied).item(), 0)

    def test_gallery(self):
        # Check against separate distances to each exemplar, with the crops shuffled.
        p35, p39, p40 = self.pages
        galleries, unique = a.examples(p35, p39, self.bank[1])
        positions = m.CLEAR[::-1]
        crops = [s.views(p40, m.boxes()[i], (0, 0))[0][1] for i in positions]
        boxes = m.f.boxes()[0]
        keys = sorted(boxes)
        for k, g in enumerate(galleries):
            votes = a.read(crops, g)
            self.assertEqual(votes.shape, (22, 72 if k else 1))
            for index in unique if k else [0]:
                if k:
                    pair = [keys[j] for j in self.bank[1][index, [1, 3]]]
                    self.assertEqual([j for _, j in pair], [1, 3])
                    refs = [s.x.tight(p39, boxes[key], (0, 0)) for key in pair]
                else:
                    refs = [s.x.tight(p35, s.x.r.boxes()[j], (0, 0)) for j in (0, 2)]
                feature = s.r.descriptor if k < 2 else s.x.feature
                guesses = []
                for keep in (False, True):
                    vec = np.stack([feature(c, keep) for c in crops])
                    d1, d3 = (
                        np.linalg.norm(vec - feature(r, keep), axis=1) ** 2
                        for r in refs
                    )
                    guesses.append(np.where(d1 < d3, 1, 3))
                expected = np.where(guesses[0] == guesses[1], guesses[0], 0)
                np.testing.assert_array_equal(votes[:, index], expected)

    def test_direct_search(self):
        # Search only strict candidates, with the ink in the three possible orders.
        rows = h.q.linked()[1]
        for sh in ((-2, 2), (0, 0), (2, -2)):
            ink = m.views(self.pages[2], self.bank, sh, False)[1][:, :, [0, 17, 71]]
            for batch in a.cases():
                tables = np.stack([ids for *_, ids in batch])
                out = a.proposals(ink, tables)
                for pred, ids in zip(out, tables, strict=True):
                    left, right = ids.copy(), ids.copy()
                    left[[11, 12]] = ids[[12, 11]]
                    right[[16, 17]] = ids[[17, 16]]
                    score = np.vstack(
                        [h.q.totals(ink, seq, rows) for seq in (ids, left, right)]
                    )
                    self.assertFalse(h.q.tied(score).any())
                    part, which = np.divmod(score.argmax(axis=0), len(rows))
                    here = part == 1
                    value = (rows[which, 11:13] == [2, 4]).all(axis=1)
                    np.testing.assert_array_equal(
                        pred, np.column_stack([part != 0, here, here & value])
                    )

    def test_replay(self):
        results, isolated = a.run(*self.pages)
        offsets = o.compare(*self.pages)
        self.assertEqual(len(results), 3 * 75)
        for (name, kind, i, j), v in results.items():
            self.assertTrue(v[0] >= v[1] >= v[2] == sum(v[3:]))
            if kind != "replace":
                self.assertEqual(v[0], 1800 if kind == "reverse" else 0)
            if name == a.READERS[0]:
                claim, single, cross = offsets[kind, i, j]
                self.assertEqual((claim, single), (v[2], v[3]))
                self.assertTrue(0 <= cross <= single)
        for name in a.READERS:
            self.assertEqual(
                sum(results[name, "replace", 11, j][0] for j in a.DONORS), 3 * 1537
            )
            for j in m.CLEAR:
                self.assertEqual(
                    isolated[name, j].sum(), 25 if name == a.READERS[0] else 150
                )
        full = sum(v for (kind, i, j), v in offsets.items() if kind == "replace")
        np.testing.assert_array_equal(full, [22676, 2988, 312])
        for size, votes in z.grid(self.pages[0], self.pages[2]):
            for j, labels in votes.items():
                if size == 2:
                    np.testing.assert_array_equal(
                        np.bincount(labels, minlength=4)[[1, 3, 0]],
                        isolated[a.READERS[0], j],
                    )
                elif h.KEY[j] == 5:
                    self.assertTrue((labels == 5).all())
            cross = np.array([sh in o.CROSS for sh in s.SHIFTS])
            self.assertEqual(cross.sum(), 5)
            counts = z.fixed(results, votes, cross)
            self.assertEqual(counts["reverse"], 54000 if size == 2 else 3600)
            self.assertEqual(counts["replace"], 0)

    def test_shift_votes(self):
        p35, _, p40 = self.pages
        votes = o.votes(p35, p40)
        gallery = a.examples(p35, self.pages[1], self.bank[1])[0][0]
        boxes = m.boxes()
        for sh in s.SHIFTS:
            self.assertEqual(len(set(o.windows(sh))), 5)
        keys = list(votes)
        crops = [s.views(p40, boxes[j], sh)[0][1] for j, sh in keys]
        np.testing.assert_array_equal(
            a.read(crops, gallery)[:, 0], list(votes.values())
        )
        self.assertEqual(
            set(votes),
            set(
                product(
                    np.r_[h.QUARTERS, h.HALVES, a.DONORS],
                    {sh for p in s.SHIFTS for sh in o.windows(p)},
                )
            ),
        )
        self.assertEqual([votes[6, (0, y)] for y in range(-2, 3)], [3, 3, 0, 1, 1])


if __name__ == "__main__":
    unittest.main()
