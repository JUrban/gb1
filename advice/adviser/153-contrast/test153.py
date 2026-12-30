"""Integrity, control and photo regression checks."""

import unittest

import numpy as np

import controls153 as c
import score153 as s
import terms153 as t


class Check(unittest.TestCase):
    def test_terms(self):
        self.assertEqual(t.change("ab", "cad", "cbd"), (1, 0))
        self.assertEqual(t.change("ba", "cad", "cbd"), (1, 1))
        for args in [("ab", "aa", "bb"), ("ab", "aa", "aa"), ("ab", "aa", "ac")]:
            self.assertIsNone(t.change(*args))
        with self.assertRaises(ValueError):
            t.unpack(103, r"x=y \to y=x")

    def test_edges(self):
        # Equality a=b with two available substitution positions.
        ink = np.arange(36).reshape(6, 6)
        expected = [
            [ink[0, 2] + ink[1, 4] + ink[3, 5], ink[1, 2] + ink[0, 4] + ink[3, 5]],
            [ink[0, 3] + ink[1, 5] + ink[2, 4], ink[1, 3] + ink[0, 5] + ink[2, 4]],
        ]
        np.testing.assert_array_equal(s.edges(ink, np.arange(6)), expected)
        self.assertEqual(s.optimum(np.zeros((2, 3)), first=1), [(1, 0), (1, 2)])
        self.assertEqual(s.optimum(np.array([[3, 1], [6, 1]])), [(1, 0)])

    def test_hidden(self):
        points, indices = t.sites()
        self.assertEqual(len(points), 80)
        self.assertEqual(len({p.photo for p in points}), 4)
        a = np.random.default_rng(153).random((len(points), len(points)))
        for addr, row in indices.items():
            b = a.copy()
            results = row[-t.arity(addr[0]) :]
            b[results, :] = np.nan
            b[:, results] = np.nan
            before, _ = s.lists(a, indices, hide=addr)
            after, _ = s.lists(b, indices, hide=addr)
            for p in t.ROWS:
                np.testing.assert_array_equal(before[p], after[p])
                self.assertTrue(np.isfinite(after[p]).all())

    def test_reader_edits(self):
        # Test the arguments only. J/I on 102 and a spanning brace on 109
        # concern other parts of the readings.
        for (page, n), key, position in t.answers():
            self.assertIsNotNone(position)
            paths = sorted(
                (t.f.ROOT / "annotations/gaps2930/answers").glob(
                    f"wave*/[cf]*/page{page:03}.edits.tsv"
                )
            )
            self.assertEqual([p.parent.name[0] for p in paths], ["c", "f"])
            for path in paths:
                lines = [
                    v.split("\t")[3]
                    for v in path.read_text().splitlines()
                    if v.startswith(f"r{n:02}\t") and "$" in v
                ]
                raw = lines[-1].strip("$ ").removeprefix(r"\{")
                if page == 102:
                    raw = raw.replace("J(", "I(")
                self.assertEqual(t.unpack(page, raw), key)

    def test_photos(self):
        items = {addr: v[0] for addr, _, v in t.answers()}
        truth = {p: tuple(items[p, n] for n in ns) for p, ns in t.ROWS.items()}
        dx, img, indices = next(t.matrices())
        self.assertEqual(dx, 0)
        self.assertEqual(truth[102], (1, 0))
        readings = dict(s.variants(*s.lists(img, indices)))
        for page in t.MAIN:
            for method in ["forward", "local", "list", "parallel"]:
                self.assertEqual(readings[page][method], truth[page])
        missing = s.missing(img, indices, truth, t.MAIN)

        def correct(tag):
            return sum(v == (truth[p][i],) for p, i, v in missing[tag])

        self.assertEqual(
            [correct(tag) for tag in ("local", "list", "parallel", "reply")],
            [5, 5, 7, 3],
        )
        self.assertEqual(readings[109]["list"], truth[109])

    def test_template_order(self):
        for swap, n, formal, combined in c.template_scores(0):
            expected = t.ROWS[57].index(n) ^ int(swap)
            self.assertEqual(formal.argmax(), expected)
            self.assertEqual(combined.argmax(), expected)


if __name__ == "__main__":
    unittest.main()
