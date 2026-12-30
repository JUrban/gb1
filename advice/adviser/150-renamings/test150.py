"""Checks on masked discovery, paired controls and actual source pixels."""

import unittest
from collections import Counter

import numpy as np

import find150 as f
import photo150 as p
import score150 as score


def search(lines, mode="whole"):
    forms, text, _, _ = f.prepare(lines)
    return list(f.find(forms, text, {k: v[0] for k, v in lines.items()}, mode))


class Text(unittest.TestCase):
    def test_independent_masks(self):
        self.assertEqual(f.mask(r"(x) \frA(x)\seq A(b)"), ("(□)\\frA(□)→A(□)", "xxb"))
        rows = {(1, 3): ("T", r"$(x)A(x)$ durch Umbenennung $(y)A(y)$")}
        altered = {(1, 3): ("T", r"$(x)A(b)$ durch Umbenennung $(x)A(z)$")}
        self.assertEqual(search(rows), search(altered))
        self.assertEqual(search(rows)[0].signal, "name")
        self.assertFalse(score.consistent("xx", "xy"))
        self.assertFalse(score.consistent("xy", "xx"))
        self.assertTrue(score.consistent("xxb", "yyc"))

    def test_nearest_and_boundaries(self):
        rows = {
            (1, 1): ("M", "$(x)A(x)$"),
            (1, 2): ("T", "Umbenennung $(x)A(x)$"),
            (1, 5): ("T", "$(y)A(y)$ einsetzen"),
            (1, 9): ("T", "$(x)A(x)$"),
            (2, 1): ("T", "$(z)A(z)$"),
        }
        a, b = search(rows)
        self.assertEqual((a.layer, a.signal), ("mixed", "name"))
        self.assertEqual(
            (b.before.address.row, b.after.address.row, b.signal), (2, 5, "none")
        )
        self.assertEqual(
            score.machine_signal(b, rows, {(1, 2): "¤", (1, 5): "¤"}), None
        )

    def test_masked_grammar(self):
        self.assertEqual(
            list(f.roles(f.mask(r"(Ex)\mathfrak{A}(x)")[0])),
            [(("E", r"\mathfrak{A}"), 0)],
        )
        for x in ("(x)(Ey)A(y)", "A(x)B(x)", "(x)A(x,y)"):
            self.assertFalse(list(f.roles(f.mask(x)[0])))
        self.assertFalse(search({(1, 1): ("T", r"$a+b?$ $\text{abc}$ $c+d$")}))

    def test_pages(self):
        photos = f.pages()
        self.assertFalse(set(photos) & (f.RESERVED | {24, 44, 65, 84, 90, 112}))
        with self.assertRaises(ValueError):
            f.rows([24])
        lines = f.rows(photos)
        forms, text, words, key = f.prepare(lines)
        layers = {k: v[0] for k, v in lines.items()}
        self.assertEqual(Counter(layers.values()), {"T": 1114, "M": 1280})
        self.assertEqual(len(forms), 856)
        self.assertEqual(sum(f.cue(v) == "name" for v in words.values()), 6)
        for mode, count in (("whole", 111), ("prefix", 81)):
            hits = list(f.find(forms, text, layers, mode))
            self.assertEqual(len(hits), count)
            self.assertEqual(len({e.after.address for e in hits}), count)
            active = [e for e in hits if e.signal != "none" and e.layer == "T"]
            self.assertEqual(
                [
                    (e.before.address.page, e.before.address.row, e.after.address.row)
                    for e in active
                ],
                [(66, 13, 14), (82, 20, 22)],
            )
            self.assertEqual(
                score.machine_signal(
                    active[-1], lines, score.machine_rows(photos, lines)
                ),
                "other",
            )
        bad = [
            str(a.address)
            for a in forms
            for _, i in a.pairs
            if key[a.address][i] != key[a.address][i + 1]
        ]
        self.assertEqual(bad, ["73.16/1", "73.19/1"])


class Ink(unittest.TestCase):
    def test_independent_replay(self):
        data, y = p.p.inventory()
        table = p.p.compare(data)
        q = p.p.galleries(data, table, 6)
        state = p.t.read(table, data, q, y[q])
        matrix = p.columns(data)
        self.assertEqual(matrix.shape, (246, 5, 6))
        self.assertEqual(p.source_names(), "xxxxyy")
        # Rebuild each gallery from scratch with the ordered list of labels.
        rules = {
            "same20": ([0, 1], "xx"),
            "declarations": ([0, 4], "xy"),
            "propagate": ([0, 1, 4, 5], "xxyy"),
            "repeat20-21": ([0, 1, 2, 3], "xxxx"),
            "constant": ([0, 1, 4, 5], "xxxx"),
        }
        for k in range(5):
            cols = matrix[:, k, :]
            choices = p.policies(state, cols, p.source_names())
            for j, ids in enumerate(q):
                prior = table.sim[:, ids]
                before = y[ids][prior.argmax(1)]
                keep = ~np.isin(data.rows, data.rows[ids])
                for policy, (which, names) in rules.items():
                    gallery = np.column_stack([prior, cols[:, which]])
                    labels = np.r_[y[ids], list(names)]
                    pred = labels[gallery.argmax(1)]
                    np.testing.assert_array_equal(pred, choices[policy][j])
                    if j == k == 0:
                        self.assertEqual((pred[238], y[238]), ("x", "y"))
                        delta = (pred[keep] == y[keep]).sum() - (
                            before[keep] == y[keep]
                        ).sum()
                        self.assertEqual(
                            delta,
                            dict(zip(rules, [4, 5, 6, 8, 4], strict=True))[policy],
                        )


if __name__ == "__main__":
    unittest.main()
