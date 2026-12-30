"""Check the syntax and rebuild the selected galleries without incremental updates."""

import unittest
from types import SimpleNamespace

import numpy as np

import rename149 as ren

s, p, t, r, m = ren.s, ren.p, ren.t, ren.r, ren.m


class Grammar(unittest.TestCase):
    def test_roles(self):
        self.assertEqual(
            list(r.links(r"$(□1) A(□2) \seq A(□3)$")),
            [("unary", 1, 2), ("across", 1, 3)],
        )
        self.assertEqual(list(r.links(r"$\frB(□1) \frB(□2)$")), [])
        self.assertEqual(
            list(r.links(r"$(□1)\frB(□2) (E□3) \frB(□4)$")),
            [("unary", 1, 2), ("unary", 3, 4)],
        )
        self.assertEqual(list(r.links(r"$(□1)(E□2)(□3 < □4)$ $(X)(□5)U(□6)$")), [])
        self.assertEqual(
            list(r.links(r"$(E□1)(□2=□3)$")), [("left", 1, 2), ("right", 1, 3)]
        )
        self.assertEqual(list(r.links(r"$(□1)$ and $A(□2)$")), [])
        self.assertEqual(list(r.links(r"$(□1)A(□2,□3)$")), [])

    def test_copy_does_not_know_second_answer(self):
        state = SimpleNamespace(
            best=np.array([[3, 4, 0]]), prediction=np.array([list("abc")])
        )
        a, b = np.array([3, 7, 0]), np.array([2, 7, 1])
        x, y = np.array(["x"]), np.array(["y"])
        same = s.compare(state, a, b, x, x)
        diff = s.compare(state, a, b, x, y)
        for k in ("decl", "copy", "guess_x"):
            np.testing.assert_array_equal(same[k][0], diff[k][0])
        self.assertTrue(diff["copy"][1].item())
        self.assertEqual("".join(diff["copy"][0][0]), "axx")
        self.assertEqual("".join(diff["ask2"][0][0]), "axy")


class Scans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.y = p.inventory()
        cls.pairs = list(r.inventory(cls.data))
        cls.extra = list(m.placements(cls.data, cls.pairs))
        cls.table = p.compare(cls.data)
        cls.matrix = m.scores(cls.data, cls.extra)
        cls.q = p.galleries(cls.data, cls.table, 12)

    def test_names_and_sources(self):
        unary = [x for x in self.pairs if x.role == "unary"]
        located = [x for x in unary if x.located()]
        self.assertEqual((len(unary), len(located)), (14, 10))
        self.assertEqual({(self.y[x.a], self.y[x.b]) for x in located}, {("x", "x")})
        self.assertEqual(len(self.extra), 8)
        for e in self.extra:
            if e.row in ("p066_r14", "p118_r08"):
                self.assertEqual("".join(e.names), "yy")
                self.assertEqual(ren.readings()[e.row], ["yy", "yy"])
        self.assertEqual({e.reader for e in self.extra}, {"opus", "sonnet"})
        self.assertEqual(
            sum(
                x.located() and self.y[x.a] != self.y[x.b]
                for x in self.pairs
                if x.role == "across"
            ),
            3,
        )

    def test_score_columns(self):
        # Both readers supply the same mark for these declarations as 148.
        for i, e in enumerate(self.extra):
            if e.row.startswith("p118"):
                self.assertEqual(self.data.sites[e.existing[0]].x, e.sites[0].x)
                np.testing.assert_array_equal(
                    self.matrix[:, i, 0], self.table.sim[:, e.existing[0]]
                )
        i = next(i for i, e in enumerate(self.extra) if e.row == "p066_r14")
        base = self.q[0]
        self.assertTrue(m.available(self.data, base[None, :], self.extra[i])[0])

    def test_one_answer(self):
        data, y, q, table = self.data, self.y, self.q, self.table
        state = t.read(table, data, q, y[q])
        res = s.primary(data, y, table, state, self.pairs, 238)
        self.assertEqual(len(res), 4)
        for pages, (avail, z) in res.items():
            self.assertTrue(avail[0])
            for policy in ("guess_x", "ask2"):
                np.testing.assert_array_equal(z["copy"][avail], z[policy][avail])
            source = data.photos[np.flatnonzero(data.pages == pages[0])[0]]
            for j in np.flatnonzero(avail):
                start = q[j].tolist()
                span_pairs = [
                    (a, b)
                    for a, b in data.pairs[source]
                    if a not in start and b not in start
                ]
                candidates = list(dict.fromkeys(k for ab in span_pairs for k in ab))
                first = next(
                    x
                    for x in self.pairs
                    if x.role == "unary"
                    and x.located()
                    and data.pages[x.a] in pages
                    and x.a not in start
                    and x.b not in start
                )
                keep = ~np.isin(data.rows, data.rows[start]) & (data.photos != source)
                prior = table.sim[keep][:, start]
                delta = (
                    (table.sim[keep][:, candidates] - prior.max(1)[:, None])
                    .clip(min=0)
                    .sum(0)
                )
                best = candidates[delta.argmax()]
                for name, ids in {
                    "early": [candidates[0]],
                    "reuse": [best],
                    "decl": [first.a],
                    "arg": [first.b],
                    "copy": [first.a, first.b],
                }.items():
                    bank = start + ids
                    before = y[start][prior.argmax(1)]
                    after = y[bank][table.sim[keep][:, bank].argmax(1)]
                    net = (after == y[keep]).sum() - (before == y[keep]).sum()
                    self.assertEqual(net, z[name][j, 2])

    def test_joint_replay(self):
        d, q, y = self.data, self.q, self.y
        check = r.addresses(d)["p123_r10", 4]
        self.assertEqual((check, y[check]), (238, "y"))
        for reader, valid, z in ren.replays(
            d, y, self.table, q, self.pairs, self.extra, self.matrix
        ):
            i = next(
                i
                for i, e in enumerate(self.extra)
                if e.row == "p066_r14" and e.reader == reader
            )
            self.assertEqual(z["row12"][0, :4].tolist(), [8, 1, 7, 3])
            self.assertEqual(z["propagate"][0, :4].tolist(), [11, 0, 11, 4])
            self.assertEqual(z["row12"][0, 9], 1)
            self.assertEqual(z["propagate"][0, 9], 0)
            for j, start in enumerate(q):
                self.assertEqual(valid[j], not set(start) & {15, 16})
                if not valid[j]:
                    continue
                keep = (d.pages != 66) & ~np.isin(d.rows, d.rows[start])
                old = self.table.sim[:, start]
                cols = np.column_stack((self.table.sim[:, [15, 16]], self.matrix[:, i]))
                names = np.array(list("xxyy"))
                good = y[start][old.argmax(1)] == y
                for policy, extra in {
                    "row12": [0, 1],
                    "declarations": [0, 2],
                    "propagate": [0, 1, 2, 3],
                }.items():
                    sim = np.column_stack((old, cols[:, extra]))
                    pred = np.concatenate((y[start], names[extra]))[sim.argmax(1)]
                    now = pred == y
                    fixes = (keep & now & ~good).sum()
                    harms = (keep & good & ~now).sum()
                    exact = sum(
                        int(all(now[g])) - int(all(good[g]))
                        for g in d.groups
                        if all(keep[g])
                    )
                    self.assertEqual(
                        z[policy][j, :4].tolist(), [fixes, harms, fixes - harms, exact]
                    )


if __name__ == "__main__":
    unittest.main()
