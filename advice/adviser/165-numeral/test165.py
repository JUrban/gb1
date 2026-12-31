"""Check the page masks against a direct replay of the independent row scorer."""

import unittest
from collections import Counter

import numpy as np

import neither165 as extra
import numeral165 as n


def rerank(mat, key):
    """Use 159's ranked rows, discarding incompatible readings one by one."""
    ranked = [(gain, sum(rows, ())) for gain, rows in n.x.r.proposals(mat, "set")]
    first, second = ranked[0][1], ranked[1][1]
    j = next(i for i in range(14) if first[i] != second[i])
    answer = key[j]

    def solve(allowed):
        choices = [(gain, page) for gain, page in ranked if allowed(page)]
        return choices[0][1] == key and (
            len(choices) == 1 or choices[0][0] > choices[1][0] + n.TOL
        )

    def which(v):
        return v if v in (first[j], second[j]) else None

    lengths = solve(lambda page: len(str(page[j])) == len(str(answer)))
    binary = solve(lambda page: (page[j] == first[j]) == (answer == first[j]))
    three = solve(lambda page: which(page[j]) == which(answer))
    full = [solve(lambda page, i=i: page[i] == key[i]) for i in range(14)]
    return j, three, (first == key, lengths, binary, full[j], sum(full) / 14, any(full))


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image = n.x.r.mask()

    def test_keys_and_weights(self):
        weights = Counter()
        for group, ids, key, w in n.cases():
            np.testing.assert_array_equal(n.p.REAL[ids], key)
            if group == "changed":
                self.assertNotIn(8, ids)
                weights[tuple(key)] += w
        self.assertEqual(set(weights), set(map(tuple, n.q.PAGES)) - {tuple(n.q.BASE)})
        for value in weights.values():
            self.assertAlmostEqual(value, 1.0)

    def test_ties(self):
        scores = np.zeros(len(n.q.PAGES))
        with self.assertRaises(ValueError):
            n.question(scores)
        scores[5] = 1
        site = n.question(scores)
        self.assertTrue(site.tied)
        self.assertEqual(site.second, 0)
        # A correct answer can leave an unresolved tie.
        j = site.pos
        k = next(
            i
            for i, row in enumerate(n.q.PAGES)
            if row[j] != n.q.PAGES[5, j] and (n.q.PAGES[:, j] == row[j]).sum() > 1
        )
        r = n.evaluate(scores, n.q.PAGES[k], np.arange(14), 1)
        self.assertFalse(r.numeral)

    def test_row_search(self):
        for keep in (False, True):
            for shift in ((0, 0), (-2, -2), (2, 2)):
                mat = n.scores(self.image, shift, keep)
                for _, ids, key, w in n.cases():
                    totals = mat[ids, n.q.PAGES - 1].sum(axis=1)
                    r = n.evaluate(totals, key, ids, w)
                    j, three, expected = rerank(mat[ids], tuple(key))
                    self.assertEqual(r.site.pos, j)
                    self.assertEqual(r.source, ids[j])
                    self.assertEqual(tuple(r[3:9]), expected)
                    ok = extra.compatible(n.q.PAGES, r.site, key)
                    best = np.flatnonzero(ok & (totals >= totals[ok].max() - n.TOL))
                    self.assertEqual(
                        three,
                        len(best) == 1 and np.array_equal(n.q.PAGES[best[0]], key),
                    )

    def test_replay_and_flips(self):
        for keep, baseline in ((False, 95.44), (True, 96.56)):
            groups = n.collect(self.image, keep)
            for name, rows in groups.items():
                self.assertFalse(any(r.site.tied for r in rows))
                expected = {"changed": baseline, "actual": 100, "intact": 92}[name]
                for limit in (n.LIMIT, np.inf):
                    ask, raw, scores, exposed, gains, more = n.summary(rows, limit)
                    self.assertAlmostEqual(raw, expected)
                    self.assertAlmostEqual(scores[1] - raw, gains.sum())
                    self.assertAlmostEqual(scores[2] - scores[1], more.sum())
                    self.assertLessEqual(exposed.sum(), ask + 1e-9)
                    # Replay a consistent inversion on the most exposed source.
                    donor = exposed.argmax()
                    correct = 0
                    for r in rows:
                        if r.site.gap > limit:
                            win = r.raw
                        else:
                            # No runner-up ties. A yes keeps first, a no takes second.
                            truth = (
                                n.q.PAGES[r.site.best, r.site.pos] == n.p.REAL[r.source]
                            )
                            yes = bool(truth) != (r.source == donor)
                            win = r.rank == (1 if yes else 2)
                        correct += r.weight * int(win)
                    self.assertAlmostEqual(
                        100 * correct / sum(r.weight for r in rows),
                        scores[1] - exposed[donor],
                    )


if __name__ == "__main__":
    unittest.main()
