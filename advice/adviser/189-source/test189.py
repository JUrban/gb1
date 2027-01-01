"""Replay source checks and all target decisions from squared digit distances."""

import unittest
from collections import Counter
from itertools import combinations, permutations

import numpy as np

import pool189 as pool
import source189 as src

inv = src.inv


def features(mask):
    return np.stack(
        [inv.loc.n.c.t.s.r.descriptor(mask, keep) for keep in (False, True)]
    )


def distance(a, b):
    return ((a - b) ** 2).sum(axis=1) / 2


def assign(ids, bank, refs, view=None):
    losses = []
    for labels in permutations(("11", "12", "21")):
        d = sum(
            distance(bank[i][k], refs[x])
            for i, label in zip(ids, labels, strict=True)
            for k, x in enumerate(label)
        )
        losses.append((d.mean() if view is None else d[view], labels))
    first, second = sorted(losses)[:2]
    return None if second[0] - first[0] <= 1e-10 else first[1]


def predict(t, bank, labels, share):
    calls = []
    for j in t.targets:
        pair = []
        for k in range(2):
            scores = []
            for digit in "12":
                costs = [
                    distance(bank[j][k], bank[i][s])
                    for i, text in zip(t.source, labels, strict=True)
                    for s, d in enumerate(text)
                    if digit == d and (digit in share or k == s)
                ]
                scores.append(np.mean(costs))
            pair.append(
                -1 if abs(scores[0] - scores[1]) <= 1e-10 else np.argmin(scores)
            )
        calls.append(pair)
    return calls


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = inv.loc.inputs()
        cls.boxes, cls.cuts, cls.one, cls.twos = data
        cls.results = src.run(*data)
        cls.pooled = {cut: pool.experiment(*data, cut) for cut in (0, "parts")}
        cls.bank = {
            cut: [[features(m) for m in pair.get(cut, pair[0])] for pair in cls.cuts]
            for cut in inv.CUTS
        }
        cls.refs = {
            key: {"1": features(cls.one), "2": features(two)}
            for key, two in cls.twos.items()
        }

    def test_source_split(self):
        counts = Counter(r.group for r in self.results)
        self.assertEqual(
            counts, {"original": 2, "control": 12, "duplicate": 24, "22": 9}
        )
        self.assertEqual(sum(len(r.correct) for r in self.results), 315)
        photos = inv.loc.ink.f.pages()
        self.assertEqual(len({photos[p] for p in (35, 40, 83, 86)}), 4)
        for page, xs in [(83, [1286, 1491, 1771]), (86, [334, 605, 918])]:
            cases = [r.trial for r in self.results if r.trial.page == page]
            orig = cases[0]
            self.assertEqual(sorted(self.boxes[i].bounds[0] for i in orig.source), xs)
            donors = {
                j
                for j, b in enumerate(self.boxes)
                if b.page == page and b.label in inv.LABELS
            } - set(orig.source)
            self.assertEqual(
                Counter((t.slot, t.donor) for t in cases[1:]),
                Counter((i, j) for i in orig.source for j in donors),
            )
            for t in cases:
                self.assertTrue(
                    all(self.boxes[j].page == {83: 86, 86: 83}[page] for j in t.targets)
                )
                self.assertEqual(len(set(t.targets)), 10 if page == 83 else 5)
                if t.slot is not None:
                    self.assertEqual(
                        set(t.source), set(orig.source) - {t.slot} | {t.donor}
                    )

    def test_flags(self):
        for t, _, d, _, _ in self.results:
            ids = t.source
            base = self.refs[inv.loc.FIXED]
            names = assign(ids, self.bank[0], base)
            self.assertEqual(names, d.names)
            self.assertEqual(
                d.views,
                tuple(
                    assign(ids, self.bank[c], base, v) for c in inv.CUTS for v in (0, 1)
                ),
            )
            self.assertEqual(
                d.denominators,
                tuple(assign(ids, self.bank[0], ref) for ref in self.refs.values()),
            )
            gaps = []
            for k in (0, 1):
                distances = sorted(
                    (
                        distance(
                            self.bank[0][ids[i]][k], self.bank[0][ids[j]][k]
                        ).mean(),
                        names[i][k] == names[j][k],
                    )
                    for i, j in combinations(range(3), 2)
                )
                (same,) = [a for a, is_same in distances if is_same]
                gaps.append(min(a for a, is_same in distances if not is_same) - same)
            np.testing.assert_allclose(d.ones, gaps, atol=1e-12)
            self.assertEqual(
                d.flags(),
                (
                    len({names, *d.views}) > 1,
                    len({names, *d.denominators}) > 1,
                    min(gaps) <= 1e-10,
                ),
            )

    def test_source_only(self):
        for r in self.results:
            t = r.trial
            restricted = {i: self.cuts[i] for i in t.source}
            other = src.assess(restricted, t.source[::-1], self.one, self.twos)
            self.assertEqual(other.names, r.decision.names[::-1])
            self.assertEqual(other.flags(), r.decision.flags())
        tie = src.Decision(None, (None,), (None,), (1.0, 1.0))
        self.assertEqual(tie.flags(), (True, True, True))

    def test_transfer(self):
        base = self.refs[inv.loc.FIXED]
        for t, _, d, correct, fallback in self.results:
            truth = np.array(
                [[int(x) - 1 for x in self.boxes[i].label] for i in t.targets]
            )
            direct = np.array(
                [
                    [
                        np.argmin([distance(a, b).mean() for b in base.values()])
                        for a in self.bank[0][i]
                    ]
                    for i in t.targets
                ]
            )
            np.testing.assert_array_equal(fallback, (direct == truth).all(axis=1))
            for cut, output in self.pooled.items():
                bank = self.bank[cut]
                names = assign(t.source, bank, base)
                calls = np.array(
                    [predict(t, bank, names, share) for share in pool.POOL]
                )
                np.testing.assert_array_equal(calls == truth, output[t])
                if cut == 0:
                    np.testing.assert_array_equal(output[t][0].all(axis=1), correct)

    def test_paired_losses(self):
        expected = []
        for r in self.results:
            t = r.trial
            if t.slot is None or self.boxes[t.slot].label == self.boxes[t.donor].label:
                continue
            controls = [
                a.correct.astype(int)
                for a in self.results
                if a.trial.slot == t.slot
                and self.boxes[a.trial.donor].label == self.boxes[t.slot].label
            ]
            expected.append(np.mean(np.stack(controls) - r.correct))
        np.testing.assert_allclose(
            [x for _, x in src.matched(self.results)], expected, atol=1e-12
        )
        for rows in self.pooled.values():
            data = np.concatenate([r.all(axis=2) for r in rows.values()], axis=1)
            for row, (hits, fix, harm) in zip(data, pool.totals(data), strict=True):
                self.assertEqual(hits, data[0].sum() + fix - harm)
                self.assertEqual(fix + harm, (data[0] != row).sum())


if __name__ == "__main__":
    unittest.main()
