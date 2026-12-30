"""Check bar fit, hidden names, repeated labels, routing and whole formula replay."""

import unittest
from itertools import product

import numpy as np

import ask147 as ask
import ink147 as m
import score147 as s
import transfer147 as transfer


class Rules(unittest.TestCase):
    def test_training(self):
        train, y = transfer.source()
        self.assertEqual({p for p, x, v in train.values()}, {47})
        self.assertEqual((len(y), sum(y)), (31, 11))
        self.assertEqual(transfer.threshold(np.arange(4), np.array([0, 1, 0, 1])), 2.5)
        with self.assertRaises(ValueError):
            transfer.threshold(np.arange(4), np.ones(4))

    def test_invariant(self):
        rng = np.random.default_rng(147)
        q = np.array([[0, 2, 4], [4, 1, 3], [2, 0, 3]])
        names = np.array([[1, 2, 2], [2, 2, 2], [1, 2, 3]])
        views = [rng.integers(0, 4, (9, 5, 3)) for _ in range(2)]
        ev = m.Evidence(
            views[0][:, :, 1] + views[1][:, :, 1],
            [(v.min(-1), v.max(-1)) for v in views],
        )
        read = ask.initial(ev, q, names)
        for i, ids in enumerate(q):
            outcomes = np.array(
                [
                    names[i, v[:, ids, shifts].argmax(1)]
                    for v in views
                    for shifts in product(range(3), repeat=3)
                ]
            )
            np.testing.assert_array_equal(
                read.stable[i],
                np.where((outcomes == outcomes[0]).all(0), outcomes[0], 0),
            )

    def test_repeat_name(self):
        # Either view selects A through a different example. Sum prefers B.
        a = np.array([[10, 0, 7]])
        b = np.array([[0, 10, 7]])
        ev = m.Evidence(a + b, [(a, a), (b, b)])
        ev = m.Evidence(
            np.tile(ev.sim, (3, 1)),
            [(np.tile(u, (3, 1)), np.tile(v, (3, 1))) for u, v in ev.ranges],
        )
        r = ask.initial(ev, np.array([[0, 1, 2]]), np.array([[1, 1, 2]]))
        self.assertEqual((r.current[0, 0], r.stable[0, 0]), (2, 1))

    def test_pass_and_ties(self):
        sim = np.array(
            [
                [5, 3, 1, 5, 3],
                [1, 4, 2, 5, 5],
                [1, 2, 4, 2, 3],
                [0, 0, 1, 2, 3],
                [1, 2, 1, 5, 2],
            ]
        )
        read = ask.initial(
            m.Evidence(sim, [(sim, sim)]), np.array([[0, 1, 2]]), np.array([[1, 2, 3]])
        )
        pair = np.array([[3, 4]])
        self.assertEqual(
            ask.append(sim, read, pair, np.array([[4, 5]])).tolist(), [[1, 4, 3, 5, 4]]
        )
        np.testing.assert_array_equal(
            ask.append(sim, read, pair, np.array([[4, 0]])), read.current
        )
        self.assertEqual(ask.first(np.zeros((1, 4), bool)).item(), -1)


class Scans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.l, points, cls.key = m.structure()
        cls.raw, cls.variants = transfer.signals(points, cls.l.keys)
        cls.panel = m.ink.diagrams()
        cls.ev = m.prepare(cls.panel)

    def test_bars(self):
        for k, tp, fp in [
            ("strong", 5, 0),
            ("calibrated", 29, 9),
            ("transfer", 26, 34),
        ]:
            a, b = self.key.bars, self.variants[k]
            self.assertEqual((int((b & a).sum()), int((b & ~a).sum())), (tp, fp))
        self.assertTrue(self.variants["calibrated"][self.l.keys.index("49.13b")].all())

    def test_fixed(self):
        q = self.panel.questions[None, :]
        r = ask.initial(self.ev, q, self.key.names[q], self.panel.recipients)
        choices = ask.choose(
            self.l, r, False, self.variants | {"oracle": self.key.bars}
        )

        def address(k):
            i = choices[k][0]
            return self.l.keys[i] if i >= 0 else "-"

        self.assertEqual(
            [
                address(k)
                for k in ("strong", "calibrated", "transfer", "oracle", "same")
            ],
            ["-", "49.30", "-", "49.13b", "49.13b"],
        )
        pred, _ = s.response(self.l, self.ev, r, self.key, choices["oracle"])
        ok = self.panel.recipients.copy()
        ok[self.l.ids[choices["oracle"][0]]] = False
        self.assertEqual(
            [int(((a[0] == self.key.names) & ok).sum()) for a in (r.current, pred)],
            [79, 98],
        )

    def test_scalar_replay(self):
        l, key = self.l, self.key
        rng = np.random.default_rng(144)
        q = np.stack([rng.choice(ids, size=23) for ids in self.panel.order], axis=1)
        read = ask.initial(self.ev, q, key.names[q])
        for side in (True, False):
            for (detector, policy), values in s.evaluate(
                l, self.ev, read, key, self.variants, side
            ):
                for qs, (i, _, c, f, n, before, fix, harm) in zip(
                    q, values, strict=True
                ):
                    bank = list(qs)
                    if i >= 0:
                        self.assertEqual(l.side[i], side)
                        self.assertFalse(set(l.ids[i]) & set(qs))
                        bank.extend(l.ids[i])
                        for name, available in zip(("c", "f"), (c, f), strict=True):
                            self.assertEqual(
                                available, int(bool(key.archive[name][l.ids[i]].all()))
                            )

                    def right(j, examples, detector=detector):
                        return np.array_equal(
                            key.bars[j], self.variants[detector][j]
                        ) and all(
                            key.names[max(examples, key=lambda k: self.ev.sim[t, k])]
                            == key.names[t]
                            for t in l.ids[j]
                        )

                    targets = [
                        j
                        for j, (u, v) in enumerate(l.ids)
                        if l.side[j] != side and l.rows[u] not in l.rows[qs]
                    ]
                    old = {j for j in targets if right(j, qs)}
                    new = {j for j in targets if right(j, bank)}
                    self.assertEqual(
                        (n, before, fix, harm),
                        (len(targets), len(old), len(new - old), len(old - new)),
                    )


if __name__ == "__main__":
    unittest.main()
