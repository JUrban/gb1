"""Replay the votes with explicit pairs and squared descriptor distances."""

import unittest
from unittest.mock import patch

import numpy as np

import choice177 as c
import paired177 as paired


def explicit(queries, pool, bank):
    result = []
    for i, calls in enumerate(paired.draws(queries.samples, pool, bank)):
        truth = queries.marks[i // 25].digit
        result.append(
            np.stack(
                [
                    event.mean((0, 2))
                    for event in (
                        calls == truth,
                        (calls != 0) & (calls != truth),
                        calls == 0,
                        calls == 4,
                    )
                ],
                axis=-1,
            )
        )
    return np.stack(result).reshape(len(queries.marks), 25, 10, 4)


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = c.m.inputs()
        with patch.object(c.m, "inputs", return_value=cls.source):
            cls.train, cls.text, cls.photos, cls.pool = c.inputs()
        cls.fit = c.read(cls.train, cls.pool)
        cls.results = c.read(cls.text, cls.pool)

    def test_split(self):
        marks, photos, samples, banks = self.source
        fit = {11, 47, 83, 93, 99}
        text = {3, 5, 6, 7, 8, 17, 50, 53, 66, 76, 79, 89, 101, 108}
        self.assertEqual({x.page for x in self.train.marks}, fit)
        self.assertEqual({x.page for x in self.text.marks}, text)
        self.assertEqual(
            [sum(r.digit == d for r in self.text.marks) for d in (2, 4, 8)], [9, 8, 1]
        )
        ends = {2: [22, 32, 42, 72, 102, 122], 8: [18, 58, 68, 118]}
        used = set()
        for group in (fit, text, {35, 39, 40}, *ends.values()):
            block = {photos[p] for p in group}
            self.assertTrue(used.isdisjoint(block))
            used.update(block)
        for d, pages in ends.items():
            sources = [
                samples[25 * i + c.t.CENTER]
                for i, r in enumerate(marks)
                if r.name == "end" and r.page in pages
            ]
            self.assertEqual(
                [id(x) for x in self.pool.endings[d]], [id(x) for x in sources]
            )
        self.assertEqual(
            self.pool.names,
            ["35", "39.17d4"] + [f"40.p{k}" for k in (2, 3, 6, 7, 8, 11, 12, 22)],
        )
        self.assertEqual(
            {id(x) for x in self.pool.fours},
            {
                id(x)
                for refs, labels in banks
                for x, y in zip(refs, labels, strict=True)
                if y == 4
            },
        )

    def test_all_draws(self):
        for queries, table in ((self.train, self.fit), (self.text, self.results)):
            for bank, x in zip(self.pool.banks, table, strict=True):
                np.testing.assert_allclose(
                    x, explicit(queries, self.pool, bank), atol=1e-11, rtol=0
                )

    def test_selection(self):
        prob = self.fit[:, :, c.t.CENTER, :, 3].mean(0)
        by_page = {
            p: prob[[r.page == p for r in self.train.marks]].mean(0)
            for p in (11, 47, 83, 93, 99)
        }
        for drop in [None, *by_page]:
            values = c.rates(
                self.train.marks, self.photos, self.fit, self.photos.get(drop)
            )
            expected = np.stack(
                [
                    np.mean([by_page[p] for p in pages if p != drop], 0)
                    for pages in [(11, 47, 99), (83, 93)]
                ]
            )
            np.testing.assert_allclose(values, expected)
            for start in (0, 1):
                ordered = sorted(
                    range(start, 10),
                    key=lambda j: (values[1, j] - values[0, j], values[1, j], j),
                )
                self.assertEqual(c.choose(values, np.arange(start, 10)), ordered[0])

    def test_transitions(self):
        winner = c.choose(
            c.rates(self.train.marks, self.photos, self.fit), np.arange(10)
        )
        cases = paired.transitions(self.text, self.pool, winner)
        center = self.results[:, :, c.t.CENTER].mean(axis=0)
        for axis, expected in [(2, center.mean(1)), (1, center[:, winner])]:
            actual = cases.sum(axis)
            false = np.where([r.digit == 4 for r in self.text.marks], 0, expected[:, 3])
            np.testing.assert_allclose(
                actual,
                np.column_stack(
                    (expected[:, 0], expected[:, 1] - false, expected[:, 2], false)
                ),
                atol=1e-12,
                rtol=0,
            )

    def test_tie(self):
        p = np.array([[0.9, 0.7, 0.7], [0.3, 0.1, 0.1]])
        self.assertEqual(c.choose(p, np.arange(3)), 1)
        p[0, 2] += 1e-11
        self.assertEqual(c.choose(p, np.arange(3)), 1)
        p[0, 2] += 1e-8
        self.assertEqual(c.choose(p, np.arange(3)), 2)


if __name__ == "__main__":
    unittest.main()
