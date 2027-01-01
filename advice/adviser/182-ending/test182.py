"""Independent selection, trial weights and replay of the draws of 8."""

import unittest
from itertools import combinations

import numpy as np

import evaluate182 as e
import match182 as h
import threshold182

# isort: split
import paired177
from test178 import explicit


def replay(text, pool, example):
    """Enumerate all competing draws by squared distance, including shifts."""
    pool = pool._replace(endings={2: [example], 8: pool.endings[8]})
    digits = np.repeat([r.digit for r in text.marks], 25)
    results = []
    for masks, labels in pool.banks:
        eights = [x for x, y in zip(masks, labels, strict=True) if y == 8]
        bank = ([example, *eights], np.array([2] + [8] * len(eights)))
        events = []
        for calls, truth in zip(
            paired177.draws(text.samples, pool, bank), digits, strict=True
        ):
            v = calls[:, pool.names.index("40.p2"), :]
            events.append(
                [
                    (v == truth).mean(),
                    ((v != 0) & (v != truth)).mean(),
                    (v == 0).mean(),
                    (v == 4).mean(),
                ]
            )
        results.append(events)
    return np.mean(results, axis=0).reshape(-1, 25, 4)


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ends, cls.refs = h.references()
        cls.scores, cls.winners = h.select(cls.ends, cls.refs)
        cls.train, cls.text, cls.photos, cls.pool = h.c.inputs()
        cls.examples = [*cls.ends, *cls.refs.values()]
        cls.calls = h.m.direct(
            cls.text, cls.pool, cls.pool.names.index("40.p2"), cls.examples
        ).mean(0)
        cls.table = e.aggregate(cls.text.marks, cls.photos, cls.calls)

    def test_split(self):
        sources = {self.photos[p] for p in (*h.PAGES, 40)}
        self.assertEqual(len(sources), 7)
        self.assertFalse(
            sources & {self.photos[r.page] for r in self.train.marks + self.text.marks}
        )
        old = h.b.references(self.pool)
        self.assertEqual(list(old), list(self.refs))
        for x, y in zip(
            self.examples, [*self.pool.endings[2], *old.values()], strict=True
        ):
            np.testing.assert_array_equal(x, y)

    def test_selection(self):
        desc = h.c.t.s.r.descriptor
        for i, x in enumerate(self.ends):
            for side, q in enumerate((x, x[:, ::-1])):
                distances = np.array(
                    [
                        sum(
                            np.sum((desc(q, k) - desc(z, k)) ** 2)
                            for k in (False, True)
                        )
                        for z in self.refs.values()
                    ]
                )
                np.testing.assert_allclose(
                    1 - distances / 4, self.scores[side, i], atol=1e-12, rtol=0
                )
                self.assertEqual(distances.argmin(), self.winners[side, i])
        x = self.ends[0]
        _, tied = h.select([x], {"first": x, "second": x.copy()})
        np.testing.assert_array_equal(tied, [[0], [0]])

    def test_concordance(self):
        utility = self.table[6:, 0, 0]
        for values in self.scores.reshape(-1, 8):
            agree = sum(
                (values[i] > values[j]) == (utility[i] > utility[j])
                for i, j in combinations(range(8), 2)
            )
            self.assertEqual(e.concordance(values, utility), (agree, 0))
        self.assertEqual(
            e.concordance(np.array([1.0, 1.0, 0.0]), np.array([1.0, 0.0, 0.0])), (1, 2)
        )

    def test_threshold(self):
        names, marks, calls, margin = threshold182.check(
            self.train, self.text, self.pool
        )
        old = [i for i, r in enumerate(self.train.marks) if r.digit == 4]
        self.assertEqual(marks, [self.train.marks[i] for i in old])
        self.assertEqual(len(marks), 4)
        f = self.pool.names.index("40.p2")
        desc = h.c.t.s.r.descriptor
        for i, name in enumerate(names):
            two = self.refs[name]
            raw = np.mean(
                [
                    explicit(self.train, self.pool, bank, two)
                    for bank in self.pool.banks
                ],
                axis=0,
            )
            np.testing.assert_allclose(calls[:, i], raw[old, f, :3], rtol=0, atol=1e-10)
            for k in (False, True):
                for j, line in enumerate(("text03", "text08")):
                    [q] = [
                        self.text.samples[25 * t + 12]
                        for t, r in enumerate(self.text.marks)
                        if (r.page, r.name) == (101, line)
                    ]
                    v = desc(q, k)
                    d2 = np.sum((v - desc(two, k)) ** 2)
                    d4 = np.sum((v - desc(self.pool.fours[f], k)) ** 2)
                    self.assertAlmostEqual(
                        margin[int(k), j, i], (d2 - d4) / 2, places=12
                    )

    def test_exclusion(self):
        for scores, pick in zip(
            self.scores[0], e.omit17(self.refs, self.scores[0]), strict=True
        ):
            eligible = [j for j, key in enumerate(self.refs) if key != "p17"]
            self.assertEqual(pick, max(eligible, key=lambda j: scores[j]))

    def test_votes(self):
        for i, x in enumerate(self.examples):
            np.testing.assert_allclose(
                self.calls[:, :, i], replay(self.text, self.pool, x), rtol=0, atol=1e-10
            )

    def test_averages(self):
        # Construct weights directly by counting appearances on each photograph.
        marks = self.text.marks

        def mean(idx):
            weights = np.zeros(len(marks))
            for p in (3, 7, 17, 53, 66, 76, 79, 108):
                keep = [i for i in idx if self.photos[marks[i].page] != self.photos[p]]
                weights[keep] += 1 / (8 * len(keep))
            return np.tensordot(weights, self.calls, axes=1)

        twos = [i for i, r in enumerate(marks) if r.digit == 2 and r.page != 89]
        fours = [i for i, r in enumerate(marks) if r.digit == 4]
        other = [i for i in fours if marks[i].page != 5]
        note = [i for i in fours if marks[i].page == 5]
        self.assertEqual(list(map(len, (twos, fours, other, note))), [8, 8, 7, 1])
        values = np.concatenate(
            [mean(twos), *(mean(g)[..., :3] for g in (fours, note, other))], axis=-1
        )
        expected = 100 * np.stack([values[12], values.mean(0)], axis=1)
        np.testing.assert_allclose(self.table, expected, atol=1e-10, rtol=0)
        np.testing.assert_allclose(
            self.table[6:, 0, 0],
            [64.410, 22.049, 91.146, 25, 55.903, 30.382, 91.667, 3.472],
            atol=0.00051,
            rtol=0,
        )


if __name__ == "__main__":
    unittest.main()
