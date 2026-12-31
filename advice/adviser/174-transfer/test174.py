"""Cross-check photographs, crops, two-view votes and the retry decision."""

import unittest
from collections import Counter
from itertools import product

import cv2
import numpy as np

import compare174 as c
import transfer174 as t


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.marks, cls.pages = t.inputs()
        cls.samples = list(t.crops(cls.marks, cls.pages))
        cls.refs = t.examples(cls.pages)
        cls.old, cls.votes = t.read(cls.samples, cls.refs)

    def test_inventory(self):
        photos = t.ink.f.pages()
        ends = [r for r in self.marks if r.name == "end"]
        self.assertEqual(len({photos[r.page] for r in ends}), 27)
        self.assertEqual(len(set(self.marks)), 39)
        self.assertEqual(
            Counter(r.digit for r in self.marks if r.name != "end"), {2: 8, 4: 4}
        )
        self.assertFalse(
            {photos[r.page] for r in self.marks}
            & {photos[p] for p in (29, 30, 35, 39, 40)}
        )
        self.assertEqual(set(t.SHIFTS), set(product(range(-2, 3), repeat=2)))
        self.assertEqual(len(self.refs), 128)
        self.assertEqual(len(self.samples), 975)
        self.assertEqual(t.SHIFTS[t.CENTER], (0, 0))

    def test_crops(self):
        for (r, (dx, dy)), got in zip(
            product(self.marks, t.SHIFTS), self.samples, strict=True
        ):
            x, y, u, v = r.box
            image = self.pages[r.page]
            crop = image[max(0, y + dy) : v + dy, x + dx : u + dx]
            _, labels, stats, _ = cv2.connectedComponentsWithStats(crop, connectivity=8)
            areas = stats[:, cv2.CC_STAT_AREA]
            keep = (labels > 0) & (areas[labels] >= areas[1:].max() / 10)
            i, j = np.nonzero(keep)
            expected = (crop * keep)[i.min() : i.max() + 1, j.min() : j.max() + 1]
            np.testing.assert_array_equal(got, expected)

    def test_distances(self):
        # Unit descriptors. Compare squared distances independently of the
        # similarity matrix and Boolean vote code, for all 121,875 retries.
        choices = []
        wins = []
        for keep in (False, True):
            refs = np.stack([t.s.r.descriptor(im, keep) for im in self.refs])
            d = np.stack(
                [
                    np.sum((refs - t.s.r.descriptor(im, keep)) ** 2, axis=1)
                    for im in self.samples
                ]
            )
            two, four, eight = d[:, :3].T
            a = np.where(two + 2e-10 < np.minimum(four, eight), 2, 0)
            a[four + 2e-10 < np.minimum(two, eight)] = 4
            a[eight + 2e-10 < np.minimum(two, four)] = 8
            choices.append(a)
            wins.append(
                np.minimum(two[:, None], d[:, 3:]) + 2e-10
                < np.minimum(four, eight)[:, None]
            )
        expected = np.where(choices[0] == choices[1], choices[0], 0)
        np.testing.assert_array_equal(self.old.ravel(), expected)
        np.testing.assert_array_equal(self.votes.reshape(-1, 125), wins[0] & wins[1])

    def test_examples(self):
        # Rebuild the comparison from scratch with all columns belonging to
        # the target photo physically absent from the reference matrix.
        photos = t.ink.f.pages()
        table = c.compare(self.marks, self.pages)
        np.testing.assert_allclose(table.sum(axis=-1), 1)
        centers = self.samples[t.CENTER :: 25]
        for i, r in enumerate(self.marks):
            query = self.samples[25 * i : 25 * (i + 1)]
            expected = c.outcomes(self.old[i, :, None], r.digit)
            np.testing.assert_array_equal(table[i, 0], expected)
            refs = [
                j
                for j, m in enumerate(self.marks)
                if m.name == "end"
                and m.page not in (12, 48, 62)
                and photos[m.page] != photos[r.page]
            ]
            groups = c.groups(self.marks, photos, i)
            self.assertCountEqual([j for group in groups for j in group], refs)
            self.assertEqual(
                len(refs),
                23
                if (r.name == "end" and r.page not in t.FLAGGED)
                or r.page in (83, 93, 99)
                else 24,
            )
            labels = np.array([self.marks[j].digit for j in refs])
            # Independently score the pooled reader and each centered triple.
            scores = t.a.scores(query, [centers[j] for j in refs])
            outcomes = []
            for v in scores:
                best = v.max(axis=1)
                chosen = labels[v.argmax(axis=1)]
                rival = np.where(labels[None, :] != chosen[:, None], v, -np.inf).max(
                    axis=1
                )
                outcomes.append(np.where(best > rival + 1e-10, chosen, 0))
            pool = np.where(outcomes[0] == outcomes[1], outcomes[0], 0)
            np.testing.assert_array_equal(
                c.outcomes(pool[:, None], r.digit), table[i, 3]
            )
            triples = list(product(*(np.flatnonzero(labels == d) for d in (2, 4, 8))))
            counts = Counter()
            for triple in triples:
                votes = []
                for view in scores[:, t.CENTER, :]:
                    best, runner, _ = sorted(
                        triple, key=lambda j: view[j], reverse=True
                    )
                    votes.append(
                        labels[best] if view[best] - view[runner] > 1e-10 else 0
                    )
                counts[votes[0] if votes[0] == votes[1] else 0] += 1
            right, skip = counts[r.digit], counts[0]
            manual = np.array([right, len(triples) - right - skip, skip]) / len(triples)
            np.testing.assert_allclose(table[i, 2, t.CENTER], manual)
        for idx, expected in [(slice(0, 27), [23, 0, 4]), (slice(27, None), [7, 2, 3])]:
            np.testing.assert_array_equal(table[idx, 3, t.CENTER].sum(axis=0), expected)

    def test_retry(self):
        lo, mid, hi = t.support(self.votes)
        self.assertTrue(np.all((lo <= mid) & (mid <= hi)))
        self.assertEqual(self.votes.shape, (39, 25, 5, 25))
        for i, j in zip(*np.where(self.old == 0), strict=True):
            voters = self.votes[i, j]
            self.assertEqual(lo[i, j], sum(all(v) for v in voters))
            self.assertEqual(mid[i, j], sum(v[t.CENTER] for v in voters))
            self.assertEqual(hi[i, j], sum(any(v) for v in voters))
        self.assertTrue(
            (t.retry(self.old, mid)[self.old != 0] == self.old[self.old != 0]).all()
        )
        np.testing.assert_array_equal(
            t.retry(np.array([0, 0, 0, 2, 4, 8]), np.array([1, 2, 5, 0, 5, 5])),
            [0, 2, 2, 2, 4, 8],
        )


if __name__ == "__main__":
    unittest.main()
