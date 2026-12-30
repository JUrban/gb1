"""Independent enumerations and a replay on the two photograph sets."""

import unittest
from itertools import product

import numpy as np

import ink146 as ink
import reopen146 as review
import repeat146 as r
from stable146 import invariant


def brute(x, answers, y):
    _, k, L = x.shape
    predictions = []
    for shifts in product(range(L), repeat=k):
        winners = x[:, range(k), shifts].argmax(1)
        predictions.append(answers[winners])
    pred = np.array(predictions)
    equal = pred[:, None, :] == pred[None, :, :]
    wrong = equal & (pred[:, None, :] != y)
    missing = ~np.isin(y, answers)
    return np.array(
        [
            (pred == y).sum(1).mean(),
            (~equal).sum(2).mean(),
            wrong.sum(2).mean(),
            (wrong & missing).sum(2).mean(),
            (wrong & ~missing).sum(2).mean(),
        ]
    ), np.where((pred == pred[0]).all(0), pred[0], "")


class Counts(unittest.TestCase):
    def test_flag(self):
        slots = [(k, j) for k in "abcd" for j in (0, 1)]
        ops = {
            "a": ("+", (False, True)),
            "b": ("+", (True, False)),
            "c": ("+", (True, True)),
            "d": ("-", (False, True)),
        }
        stable = np.array(["S", "S", "", "A", "A", "A", "B", "B"])
        ok = np.ones(8, bool)
        results = list(review.pairs(slots, ops, ok, stable))
        self.assertEqual(
            [(k, flag) for k, _, flag in results],
            [("a", True), ("c", False), ("d", False)],
        )
        ok[1] = False
        self.assertFalse(
            any(flag for _, _, flag in review.pairs(slots, ops, ok, stable))
        )

    def test_ties(self):
        x = np.ones((3, 4, 3), int)
        np.testing.assert_array_equal(r.winner(x), np.eye(4)[[0, 0, 0]])
        np.testing.assert_array_equal(invariant(x, np.array(list("CABA"))), ["C"] * 3)

    def test_pool(self):
        sample = np.array([i**2 for i in range(-7, 8)])
        expected = [sum(k * k for k in range(i - 2, i + 3)) for i in range(-5, 6)]
        np.testing.assert_array_equal(ink.windows(sample, 5, True), expected)
        np.testing.assert_array_equal(ink.windows(sample, 2, True), expected[3:-3])
        with self.assertRaises(ValueError):
            ink.windows(sample, 6, True)

    def test_fixed_and_invariant(self):
        y = np.array(list("BCCACAED"))
        rng = np.random.default_rng(146)
        for a in ("BBCC", "CCCC", "ABCD"):
            x = rng.integers(0, 5, (len(y), 4, 3))
            answers = np.array(list(a))
            expected, stable = brute(x, answers, y)
            np.testing.assert_allclose(
                r.fixed_stats(x, answers, y), expected, atol=1e-12
            )
            np.testing.assert_array_equal(invariant(x, answers), stable)

    def test_three_way(self):
        y = np.array(list("BSASMPAM"))
        order = [np.array(group) for group in ([0, 7], [2, 5, 6], [1, 3, 4])]
        x = np.random.default_rng(147).integers(0, 6, (8, 8, 3))
        all_sets, matched = [], []
        match = np.array(list("MAS"))
        for q in product(*order):
            keep = ~np.isin(np.arange(8), q)
            expected, _ = brute(x[keep][:, q], y[list(q)], y[keep])
            all_sets.append(expected)
            if (y[list(q)] == match).all():
                matched.append(expected)
        np.testing.assert_allclose(
            r.triple_stats(x, y, order, match),
            [np.mean(z, axis=0) for z in (all_sets, matched)],
            atol=1e-12,
        )


class Scans(unittest.TestCase):
    def test_photos(self):
        diagrams = ink.diagrams()
        results = review.review(diagrams)
        self.assertEqual(len(results), 17)
        self.assertEqual(
            [(k, n) for k, flag, n in results if flag], [("49.13b", 19), ("49.30", 9)]
        )
        located = ink.located()
        s = ink.c.diagrams()[0]
        t = ink.c.r.inventory()[0]
        self.assertEqual(len({a.photo for a in s} & {a.photo for a in t}), 1)
        self.assertFalse(
            {(a.page, a.x, a.y) for a in s} & {(a.page, a.x, a.y) for a in t}
        )
        for panel, n, unasked, baseline, narrow, stable in [
            (diagrams, 3, 147, 82, 86, (81, 56, 25)),
            (located, 16, 215, 110, 126, (84, 69, 12)),
        ]:
            ok = panel.recipients
            q = panel.questions
            a = panel.y[q]
            y = panel.y[ok]
            self.assertEqual((len(q), int(ok.sum())), (n, unasked))
            self.assertFalse(ok[q].any())
            self.assertEqual(
                int((a[panel.auto[ok][:, q].argmax(1)] == y).sum()), baseline
            )
            m = dict(ink.methods(ink.fixed(panel)))
            self.assertEqual(
                int((a[m["narrow-one"][ok, :, 5].argmax(1)] == y).sum()), narrow
            )
            wide, thin = [
                invariant(r.crop(m[k][ok], 2), a) for k in ("wide-five", "narrow-five")
            ]
            keep = (wide == thin) & (wide != "")
            self.assertEqual(
                (
                    int(keep.sum()),
                    int(((wide == y) & keep).sum()),
                    int((~np.isin(y, a) & keep).sum()),
                ),
                stable,
            )

        m = dict(ink.methods(ink.fixed(diagrams)))
        ok = diagrams.recipients
        a = diagrams.y[diagrams.questions]
        sim = r.crop(m["narrow-one"][ok], 2)
        expected, _ = brute(sim, a, diagrams.y[ok])
        np.testing.assert_allclose(r.fixed_stats(sim, a, diagrams.y[ok]), expected)
        self.assertAlmostEqual(expected[0], 81.992)
        self.assertEqual(
            np.count_nonzero(a[m["narrow-five"][ok, :, 5].argmax(1)] == diagrams.y[ok]),
            84,
        )


if __name__ == "__main__":
    unittest.main()
