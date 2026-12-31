"""Verify the box inventory, counter interface and full-page reranking."""

import re
import unittest
from collections import Counter

import numpy as np

import trial162 as t

x, q = t.x, t.q


def independent(mat, key):
    """Filter the sorted row-based proposals of 159 by the requested count."""
    pages = [sum(page, ()) for _, page in x.r.proposals(mat[:, :11], "set")]

    def digits(v):
        return len(str(v))

    raw = pages[0]
    j = next((k for k, z in enumerate(raw) if digits(z) != digits(x.c.ORDER[k])), None)
    initial = int(raw == tuple(key))
    if j is None:
        return [0] + [initial] * 6
    correct = []
    for size in [*mat[j, 11:], digits(key[j])]:
        choice = next(page for page in pages if size == 0 or digits(page[j]) == size)
        correct.append(int(choice == tuple(key)))
    return [1, initial, *correct]


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = t.f.inputs()
        cls.book = t.f.folios(cls.data[0], cls.data[1], False)

    def test_matrix(self):
        rows = x.f.rows(x.f.pages())
        matrix = t.records(t.HERE / "matrix.tsv")
        for p, n in {(p, n) for p, n, *_ in matrix}:
            line = rows[p, n][1]
            refs = [
                int(m)
                for tex in line.split("$")[1::2]
                for m in re.findall(r"[AB]_\{?(\d+)(?=\}|\b)(?!\s*n)", tex)
            ]
            if (p, n) == (83, 9):
                self.assertEqual(refs.pop(), 22)
            self.assertEqual([d for a, b, d, *_ in matrix if (a, b) == (p, n)], refs)
        held = list(t.samples(self.data))
        self.assertEqual(Counter(r[2] for r in held), {1: 87, 2: 48})
        bank = {
            t.count.word(x.tight(self.data[0][35], b, t.CENTER))
            for b in x.r.boxes()[:9]
        }
        words = [t.count.word(r[3]) for r in held]
        self.assertTrue(bank.isdisjoint(words))
        self.assertEqual(len(set(words)), len(held))

    def test_heldout_digits(self):
        # Both learned counters must see only the mask for each query.
        models = t.training(self.data[0][35])
        rows = list(t.samples(self.data))
        features = np.stack([t.count.describe(a) for _, _, _, a in rows])
        y = np.array([v for _, _, v, _ in rows])
        order = np.random.default_rng(4).permutation(len(y))
        for name, n in (("nine", 44), ("modern", 58)):
            pred = models[name].predict(features)
            np.testing.assert_array_equal(
                models[name].predict(features[order]), pred[order]
            )
            self.assertEqual(int((pred[y == 1] == 1).sum()), n)
            self.assertEqual(int((pred[y == 2] == 2).sum()), 48)

    def test_reranking(self):
        for keep in False, True:
            _, s, _ = t.f.trial(*self.data, self.book, t.CENTER, False, keep)
            # Exercise both possible answers, abstention and a varying response.
            mat = np.column_stack(
                (
                    s["loop"],
                    np.ones(14),
                    np.full(14, 2),
                    np.zeros(14),
                    np.arange(14) % 2 + 1,
                )
            )
            checked = set()
            for ctrl in x.c.controls(mat):
                for i, xs, altered in x.c.changed(ctrl):
                    checked.add((i, xs))
                    key = q.BASE.copy()
                    key[x.r.SLICES[i]] = xs
                    observed = t.decide(altered, key)
                    np.testing.assert_array_equal(observed, independent(altered, key))
                    self.assertEqual(observed[1], observed[4])
            self.assertEqual(len(checked), 100)


if __name__ == "__main__":
    unittest.main()
