"""Independent logic checks and end-to-end tests for the page 40 experiment."""

import unittest
from itertools import combinations, product

import numpy as np

import chains158 as c
import read158 as r
import return158 as ret

# read158 adds the sibling directory to the module path.
# isort: split
from audit157 import reach

t = r.t


def valid(rules, n):
    items = [(set(rule[:-1]), rule[-1]) for rule in rules]
    return all(reach([i], items) == set(range(i, n + 1)) for i in range(n + 1)) and all(
        h not in reach(b, items, j) for j, (b, h) in enumerate(items)
    )


def subsets(seq):
    for k in range(len(seq) + 1):
        yield from combinations(seq, k)


def join(factors):
    (left, small), (right, large) = factors
    for a, b in product(small, large):
        row = np.empty(24, dtype=int)
        row[left] = a
        row[right] = b
        yield row


class Proof(unittest.TestCase):
    def test_small(self):
        # Every subset of increasing nontrivial unary or binary rules.
        # Include second premises below the conclusion too.
        for n in (1, 2, 3):
            rules = []
            for i in range(n):
                for h in range(i + 1, n + 1):
                    rules.append((i, h))
                    rules.extend((i, j, h) for j in range(i + 1, n + 1) if j != h)
            brute = {frozenset(rs) for rs in subsets(rules) if valid(rs, n)}
            generated = {
                frozenset(sum(groups, ()))
                for groups in product(*(c.chains(i, n) for i in range(n)))
            }
            self.assertEqual(brute, generated)

    def test_bases(self):
        a, b = c.unordered()
        self.assertEqual((len(a), len(b)), (12, 2415))
        for group in (a, b):
            self.assertEqual(len(group), len(set(map(frozenset, group))))
        for u, v in product(a, b):
            rules = c.FIXED + u + v
            union = 0
            masks = []
            for rule in rules:
                m = t.forbidden(rule)
                union |= m
                masks.append(m)
            self.assertTrue(union == t.TARGET and t.independent(masks))
            self.assertTrue(valid(rules, 8))

    def test_layout(self):
        skeleton = tuple(
            tuple(f[0] if len(f) == 1 else None for f in rule) for rule in t.RULES
        )
        self.assertEqual(skeleton, c.FIXED + c.LAYOUT)
        self.assertEqual(t.UNCERTAIN, (17, 20))
        factors = c.factors()
        self.assertEqual([len(v) for _, v in factors], [24, 1854720])
        self.assertEqual(
            sorted(np.concatenate([s for s, _ in factors])), list(range(24))
        )
        restricted = []
        for slots, values in factors:
            keep = np.ones(len(values), dtype=bool)
            for i, col in zip(slots, values.T, strict=True):
                keep &= r.NUMS[col] == t.NUMS[i]
            restricted.append((slots, values[keep]))
        answers = sorted(tuple(r.DENS[x]) for x in join(restricted))
        self.assertEqual(len(answers), 8)
        self.assertEqual(answers, t.search()[1])

    def test_returns(self):
        factors = c.factors()
        paired = ret.paired(factors)
        candidates = np.vstack([paired[:, idx] for idx in ret.reassign()])
        self.assertEqual(len(np.unique(candidates, axis=0)), 48 * 32)
        for x in candidates:
            it = iter(x)
            rules = c.FIXED + tuple(
                tuple(next(it) if a is None else a for a in shape) for shape in c.LAYOUT
            )
            self.assertTrue(valid(rules, 8))
        styled = tuple(map(c.conventional, factors))
        all_style = list(join(styled))
        self.assertEqual(len(all_style), 576)
        matches = [x for x in all_style if all(x[i] == x[j] for i, j in ret.LINKS)]
        self.assertEqual(len(matches), 2)
        np.testing.assert_array_equal(np.array(matches), ret.paired(styled))


class Images(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fs = c.factors()
        cls.images = r.d.l.masks()
        cls.key = r.reference()

    def test_primary(self):
        for preserve, expected in (
            (False, [14, 20, 21, 21, 20]),
            (True, [14, 19, 22, 21, 20]),
        ):
            examples = dict(r.galleries(self.images, preserve))
            self.assertEqual(len(examples), 72)
            scores = examples[r.PRIMARY]
            readings = [scores.argmax(axis=1)]
            fake = self.key.copy()
            fake[list(t.UNCERTAIN)] = -1
            for _, x, tr in r.question_paths(self.fs, scores, fake):
                self.assertTrue(all(i in r.CLEAR for i, *_ in tr))
                readings.append(x)
            self.assertEqual(
                [sum(x[i] == self.key[i] for i in r.CLEAR) for x in readings], expected
            )
            paired = ret.paired(self.fs)
            for sc in examples.values():
                chosen = ret.choose(paired, sc)
                np.testing.assert_array_equal(
                    chosen[list(r.CLEAR)], self.key[list(r.CLEAR)]
                )

    def test_margin(self):
        # Compare the factorized search to direct max over all rivals per slot.
        fs = tuple(map(c.conventional, self.fs))
        pool = np.stack(list(join(fs)))
        scores = dict(r.galleries(self.images, False))[r.PRIMARY]
        search = r.read(fs, scores)
        asked = ()
        for _ in range(3):
            sums = np.array([sum(scores[i, v] for i, v in enumerate(x)) for x in pool])
            best = pool[sums.argmax()]
            loss, j = min(
                (sums.max() - sums[pool[:, i] != best[i]].max(), i)
                for i in r.CLEAR
                if np.any(pool[:, i] != best[i])
            )
            pred, (gap, slot) = search(asked)
            asked += ((j, int(self.key[j])),)
            np.testing.assert_array_equal(best, pred)
            self.assertAlmostEqual(loss, gap)
            self.assertEqual(j, slot)
            pool = pool[pool[:, j] == self.key[j]]

    def test_disputed_rival_and_tie(self):
        rows = np.array([[1, 1, 1], [1, 1, 2], [1, 2, 1], [2, 1, 1]])
        scores = np.array([4.0, 3.0, 2.0, 2.0])
        _, reply = r.ranking(
            np.array([0, 1, 17]), rows, scores, np.arange(4), set(r.CLEAR)
        )
        self.assertEqual(reply, (2, 0))


if __name__ == "__main__":
    unittest.main()
