"""Check the batched simulation against a fresh reading after each question."""

import unittest
from itertools import product
from types import SimpleNamespace

import numpy as np

import pairs148 as p
import teach148 as t


class Logic(unittest.TestCase):
    def test_stability_including_ties(self):
        # Three independent example positions per view. Two examples share
        # a name. Require every outcome to match the combined reading.
        rng = np.random.default_rng(148)
        raw = rng.integers(0, 4, size=(2, 30, 3, 3))
        table = p.Ink(None, None, raw[:, :, :, 1].sum(0), raw.min(-1), raw.max(-1))
        q = np.array([[0, 1, 2], [2, 1, 0]])
        y = np.array(list("xax"))
        z = t.read(table, SimpleNamespace(rows=np.arange(30)), q, y[q])
        for j, ids in enumerate(q):
            given = y[ids]
            possible = [
                given[v[:, ids, pos].argmax(1)]
                for v in raw
                for pos in product(range(3), repeat=3)
            ]
            expected = (np.array(possible) == z.prediction[j]).all(0)
            np.testing.assert_array_equal(expected, z.stable[j])

    def test_no_question(self):
        ids = np.arange(4)
        data = SimpleNamespace(
            rows=ids,
            photos=ids // 2,
            pairs=[np.array([[0, 1]]), np.array([[2, 3]])],
            groups=[[0, 1], [2, 3]],
        )
        sim = np.eye(4, dtype=int)
        table = p.Ink(sim, sim, sim, sim[None], sim[None])
        z = t.evaluate(
            table, data, np.array([[0, 2]]), np.array(list("abca")), controls=True
        )
        self.assertFalse(z["valid"].any())
        for k in z:
            if isinstance(k, tuple):
                self.assertTrue((z[k] == (-1 if k[1] in ("a", "b") else 0)).all())


class Scans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.y = p.inventory()
        cls.table = p.compare(cls.data)
        cls.q = p.galleries(cls.data, cls.table, 2)

    def test_boundaries(self):
        data = self.data
        tags = {
            (page, *xy[:2]): tag
            for page, contents in p.r.locations.h.prev.sites().items()
            for tag, line, _ in contents
            for _, _, _, xy in line
        }
        for pairs in data.pairs:
            order = [
                (
                    tags[data.pages[i], data.sites[i].x, data.sites[i].y],
                    data.blanks[i],
                    data.blanks[j],
                )
                for i, j in pairs
            ]
            self.assertEqual(order, sorted(order))
            a, b = pairs.T
            np.testing.assert_array_equal(data.rows[a], data.rows[b])
            self.assertTrue((data.blanks[a] < data.blanks[b]).all())
        a, b = np.concatenate(data.pairs).T
        self.assertEqual(sum(self.y[a] == self.y[b]), 128)
        self.assertEqual(len(set(zip(a, b, strict=True))), 521)
        self.assertEqual(len(set(data.rows)), 57)
        ids = set(np.flatnonzero(data.pages == 66))
        self.assertTrue({15, 16, 17} <= ids)
        self.assertIn([15, 16, 17], data.groups)
        self.assertEqual("".join(self.y[15:18]), "xxa")

    def test_prior_results(self):
        table, data, y, q = self.table, self.data, self.y, self.q[:1]
        old = p.stream.compare(table.full, y, data.order)
        self.assertEqual(old["recurring"]["scores"], [57, 93, 110])
        alt = p.stream.pass_once(table.full, y, data.order, "unfamiliar")[0]
        ok = p.ink.c.keep(len(y), [q[0], alt])
        state = t.read(table, data, q, y[q])
        right = state.prediction[0] == y
        stable = state.stable[0]
        self.assertEqual(
            (ok.sum(), right[ok].sum(), stable[ok].sum(), (right & stable)[ok].sum()),
            (215, 118, 84, 69),
        )

    def test_parallel_passages(self):
        data, table, y, q = self.data, self.table, self.y, self.q[:1]
        z = t.evaluate(table, data, q, y, controls=True)
        self.assertEqual(z["first", "net"].sum(), 35)
        self.assertEqual(z["first", "net"][z["first", "right"]].sum(), 24)
        for page in (63, 66):
            source = np.unique(data.photos[data.pages == page]).item()
            a, b = (z["first", k][source] for k in ("a", "b"))
            self.assertEqual(
                (data.blanks[a], data.blanks[b], y[a], y[b]), (1, 2, "x", "x")
            )
            ok = (data.photos != source) & ~np.isin(data.rows, data.rows[q[0]])
            before = y[q[0][table.sim[:, q[0]].argmax(1)]]
            ids = np.r_[q[0], a, b]
            after = y[ids[table.sim[:, ids].argmax(1)]]
            self.assertEqual((ok & (before != y) & (after == y)).sum(), 8)
            self.assertEqual(
                np.flatnonzero(ok & (before == y) & (after != y)).tolist(), [238]
            )
            self.assertEqual(
                (data.pages[238], data.blanks[238], y[238], after[238]),
                (123, 4, "y", "x"),
            )

    def test_independent_replay(self):
        table, data, y = self.table, self.data, self.y

        def read(ids):
            i = table.sim[:, ids].argmax(1)
            return y[np.asarray(ids)[i]]

        for strict in (False, True):
            z = t.evaluate(table, data, self.q, y, strict, controls=True)
            for i, photo in enumerate(z["photo"]):
                q = list(self.q[z["trial"][i]])
                pred = read(q)
                base = pred == y
                score = table.sim[:, q].max(1)
                rows = set(data.rows[q])
                keep = np.array(
                    [
                        s.row not in rows and data.photos[j] != photo
                        for j, s in enumerate(data.sites)
                    ]
                )
                self.assertEqual(keep.sum(), z["sites"][i])

                def stable(j, q=q, pred=pred):
                    # Try each wrong-name example at its strongest and put
                    # all other exemplars in their weakest positions.
                    for lo, hi in zip(table.low, table.high, strict=True):
                        for x in q:
                            if y[x] == pred[j]:
                                continue
                            win = max(
                                q,
                                key=lambda k, hi=hi, lo=lo, x=x: (
                                    hi[j, k] if k == x else lo[j, k]
                                ),
                            )
                            if win == x:
                                return False
                    return True

                pairs = [
                    (a, b) for a, b in data.pairs[photo] if a not in q and b not in q
                ]
                rep = [
                    (a, b)
                    for a, b in pairs
                    if pred[a] == pred[b] and (not strict or stable(a) and stable(b))
                ]
                self.assertEqual(len(rep), z["repeats"][i])

                def familiar(pair, score=score):
                    a, b = pair
                    return score[a] + score[b]

                def potential(pair, keep=keep, q=q, score=score):
                    return (
                        table.sim[keep][:, q + list(pair)].max(1) - score[keep]
                    ).sum()

                least = min(pairs, key=familiar)
                for name, pair in {
                    "least": least,
                    "early": pairs[0],
                    "first": rep[0] if rep else least,
                    "apart": min(rep, key=lambda p: table.direct[p], default=least),
                    "alike": max(rep, key=lambda p: table.direct[p], default=least),
                    "least-repeat": min(rep, key=familiar, default=least),
                    "reuse": max(pairs, key=potential),
                    "reuse-repeat": max(rep or pairs, key=potential),
                }.items():
                    self.assertEqual((z[name, "a"][i], z[name, "b"][i]), pair)
                    ids = q + list(pair)
                    new = read(ids) == y
                    self.assertEqual((keep & new & ~base).sum(), z[name, "fix"][i])
                    self.assertEqual((keep & ~new & base).sum(), z[name, "harm"][i])
                    guessed = y[ids].copy()
                    guessed[-2:] = pred[list(pair)]
                    cheap = guessed[table.sim[:, ids].argmax(1)] == y
                    self.assertEqual(
                        cheap[keep].sum() - base[keep].sum(), z[name, "unverified"][i]
                    )
                    exact = sum(
                        int(new[g].all()) - int(base[g].all())
                        for g in data.groups
                        if keep[g].all()
                    )
                    self.assertEqual(exact, z[name, "exact"][i])


if __name__ == "__main__":
    unittest.main()
