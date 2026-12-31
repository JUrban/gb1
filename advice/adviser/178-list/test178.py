"""Check the split, reselect manually and replay votes by squared distances."""

import unittest

import numpy as np

import list178 as m
import sources178 as sources

# isort: split
import paired177

c = m.c


def explicit(queries, pool, bank, example=None):
    """Enumerate all pairs. To fix a 2, offer that same ink on both sides."""
    if example is not None:
        refs, labels = bank
        pool = pool._replace(endings={2: [example], 8: pool.endings[8]})
        bank = (
            [example] + [x for x, d in zip(refs, labels, strict=True) if d == 8],
            np.array([2] + [8] * sum(labels == 8)),
        )
    rows = []
    for r, calls in zip(
        queries.marks,
        paired177.draws(queries.samples[m.CENTER :: 25], pool, bank),
        strict=True,
    ):
        events = [
            calls == r.digit,
            (calls != r.digit) & (calls != 0),
            calls == 0,
            calls == 4,
        ]
        rows.append(np.stack([x.mean(axis=(0, 2)) for x in events], axis=-1))
    return np.stack(rows)


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train, cls.text, cls.photos, cls.pool = c.inputs()
        cls.trials = list(m.trials(cls.train, cls.text, cls.photos, cls.pool))

    def test_split(self):
        addresses = [
            (3, 9),
            (7, 11),
            (17, 3),
            (53, 23),
            (66, 5),
            (76, 13),
            (79, 9),
            (108, 12),
        ]
        self.assertEqual(
            [
                (r.page, int(r.name[4:]))
                for r in self.text.marks
                if r.digit == 2 and r.page != 89
            ],
            addresses,
        )
        self.assertEqual([t.page for t in self.trials], [p for p, _ in addresses])
        sizes = []
        for t in self.trials:
            allowed = [
                r for r in self.text.marks if self.photos[r.page] != self.photos[t.page]
            ]
            self.assertEqual(t.marks, allowed)
            g = m.groups(t.marks)
            self.assertEqual(
                sorted(i for v in g.values() for i in v), list(range(len(allowed)))
            )
            self.assertEqual(len(g["list"]), 7)
            sizes.append([len(v) for v in g.values()])
            self.assertEqual(t.scores.shape, (4, 2, len(allowed), 25, 4))
            np.testing.assert_allclose(t.scores[..., :3].sum(-1), 1)
        np.testing.assert_array_equal(np.sum(sizes, axis=0), [56, 61, 8, 7])

    def test_center(self):
        train, text, pool = self.train, self.text, self.pool
        fits = np.stack([explicit(train, pool, bank) for bank in pool.banks])
        by_page = {
            p: fits[:, [r.page == p for r in train.marks], :, 3].mean((0, 1))
            for p in (11, 47, 99, 83, 93)
        }
        hit = (by_page[11] + by_page[47] + by_page[99]) / 3
        negative = by_page[83] + by_page[93]
        default = pool.names.index("40.p2")
        self.assertEqual((hit - negative / 2).argmax(), default)
        sub = [
            (r.page, x)
            for r, x in zip(train.marks, train.samples[m.CENTER :: 25], strict=True)
            if r.digit == 2
        ]
        raw = np.stack([explicit(text, pool, bank) for bank in pool.banks])
        for t in self.trials:
            i = next(
                j for j, r in enumerate(text.marks) if r.page == t.page and r.digit == 2
            )
            false = (negative + raw[:, i, :, 3].mean(0)) / 3
            pick = min(range(10), key=lambda k: (false[k] - hit[k], false[k], k))
            self.assertEqual(t.selected, pool.names[pick])
            ix = [text.marks.index(r) for r in t.marks]
            kept = c.Queries(
                t.marks, [x for j in ix for x in text.samples[j * 25 : j * 25 + 25]]
            )
            for b, bank in enumerate(pool.banks):
                donor = text.samples[i * 25 + m.CENTER]
                direct = explicit(kept, pool, bank, donor)[:, default]
                control = [
                    np.mean(
                        [
                            explicit(kept, pool, bank, x)[:, default]
                            for page, x in sub
                            if page == p
                        ],
                        axis=0,
                    )
                    for p in (83, 93)
                ]
                want = np.stack(
                    [
                        raw[b, ix, default],
                        raw[b, ix, pick],
                        direct,
                        np.mean(control, axis=0),
                    ]
                )
                np.testing.assert_allclose(
                    t.scores[:, b, :, m.CENTER], want, atol=1e-12, rtol=0
                )

    def test_existing_twos(self):
        pool = self.pool
        four = pool.names.index("40.p2")
        for name, twos, w in sources.sources(self.train, self.photos, pool):
            expected = []
            for x in twos:
                raw = np.mean(
                    [explicit(self.text, pool, b, x)[:, four] for b in pool.banks],
                    axis=0,
                )
                cases = []
                for t in self.trials:
                    ink = [
                        self.text.marks.index(r)
                        for r in t.marks
                        if r.digit == 2 and r.page != 89
                    ]
                    positive = [
                        self.text.marks.index(r) for r in t.marks if r.digit == 4
                    ]
                    cases.append(
                        [
                            raw[ink, 0].mean(),
                            raw[ink, 3].mean(),
                            raw[positive, 0].mean(),
                        ]
                    )
                expected.append(cases)
            fixed = sources.fixed(self.text, self.photos, pool, twos)
            np.testing.assert_allclose(
                fixed, np.stack(expected, axis=1), rtol=0, atol=1e-12
            )
            if name == "subscript":
                control = np.average(fixed, weights=w, axis=1)
                for v, t in zip(control, self.trials, strict=True):
                    observed = [
                        m.summary(t, "list")[3, 0],
                        m.summary(t, "list")[3, 3],
                        m.summary(t, "four")[3, 0],
                    ]
                    np.testing.assert_allclose(v, observed, atol=1e-12, rtol=0)

    def test_averaging(self):
        for t in self.trials:
            for group, digit in [("list", 2), ("four", 4)]:
                rows = [
                    i
                    for i, r in enumerate(t.marks)
                    if r.digit == digit and r.page != 89
                ]
                for b in [0, 1, None]:
                    for shift in [False, True]:
                        expected = np.mean(
                            [
                                t.scores[:, bank, i, j]
                                for i in rows
                                for bank in ([b] if b is not None else [0, 1])
                                for j in (range(25) if shift else [m.CENTER])
                            ],
                            axis=0,
                        )
                        np.testing.assert_allclose(
                            m.summary(t, group, shift=shift, bank=b),
                            expected,
                            atol=1e-12,
                            rtol=0,
                        )


if __name__ == "__main__":
    unittest.main()
