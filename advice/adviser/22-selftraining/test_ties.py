"""Brute-force reference for tied alignments on short strings, both scoring conventions."""

from itertools import product
from unittest import TestCase

from ties import aggregate, difference, one


def all_paths(ref, hyp):
    # Yield cost, match total, b-minus-a matches, and intrusions of b.
    if not ref or not hyp:
        yield (len(ref) + len(hyp), 0, 0, hyp.count("b"))
        return
    same = ref[0] == hyp[0]
    for e, m, s, i in all_paths(ref[1:], hyp[1:]):
        yield (
            e + int(not same),
            m + int(same),
            s + int(same) * (1 if ref[0] == "b" else -1),
            i + int(not same and hyp[0] == "b"),
        )
    for e, m, s, i in all_paths(ref[1:], hyp):
        yield (e + 1, m, s, i)
    for e, m, s, i in all_paths(ref, hyp[1:]):
        yield (e + 1, m, s, i + int(hyp[0] == "b"))


def exact(ref, hyp, free):
    windows = (
        [hyp[i:j] for i in range(len(hyp) + 1) for j in range(i, len(hyp) + 1)]
        if free
        else [hyp]
    )
    totals = [v for w in windows for v in all_paths(ref, w)]
    e = min(totals)[0]
    return [
        [min(vals), max(vals)]
        for vals in zip(*(v for v in totals if v[0] == e), strict=True)
    ]


class Ties(TestCase):
    def test_all_tiny(self):
        strings = ["".join(t) for i in range(4) for t in product("ab", repeat=i)]
        for free in [False, True]:
            for r, h in product(strings, repeat=2):
                out = one(r, h, {"a"}, {"b"}, free)
                want = exact(r, h, free)
                self.assertEqual(
                    [
                        out[k][::2]
                        for k in ["error", "matched", "contrast", "intrusions"]
                    ],
                    want,
                    (r, h, free),
                )

    def test_reversal(self):
        stats = one("abcd", "acbd", {"b"}, {"c"})
        self.assertEqual(stats["contrast"][::2], [-1, 1])
        self.assertEqual(stats["matched"][::2], [2, 3])
        self.assertEqual(stats["extra"][::2], [0, 1])

    def test_sum(self):
        d = [(1, "ab", {"X1": "ba", "X1p": "b"}), (2, "ab", {"X1": "a", "X1p": "ab"})]
        out = aggregate(d, {"a"}, {"b"})
        self.assertEqual(out["classes"], {"X1_only": 2, "X1p_only": 2})
        x = out["measurements"]
        self.assertEqual(
            difference(x["X1p"]["contrast"], x["X1"]["contrast"])[::2], [1, 3]
        )

    def test_synthetic_live(self):
        from unittest.mock import patch

        from ties import live, worker

        self._fixture(live, worker, patch, 364)
        self._fixture(live, worker, patch, 362)
        with self.assertRaisesRegex(ValueError, "wrong labels"):
            self._fixture(live, worker, patch, 363)

    def _fixture(self, live, worker, patch, neither):

        labels = (
            ["X1_only"] * 12
            + ["X1p_only"] * 40
            + ["both"] * 1004
            + ["neither"] * neither
        )
        data = []
        for i, k in enumerate(worker.LATER.split(",")):
            row = labels[i::10]
            data.append(
                (
                    int(k),
                    row,
                    {"C": row, "X1": row, "X1p": [w for w in row if w != "X1_only"]},
                )
            )
        with (
            patch.object(
                worker,
                "rows_vocab",
                side_effect=[{"both", "X1_only"}, {"both", "X1p_only"}],
            ),
            patch.object(worker, "load_blocks", return_value=data),
        ):
            result = live("readings")
        self.assertEqual(result["X1p_minus_X1"]["contrast"], [12] * 3)
        self.assertEqual(result["X1p_minus_X1"]["matched"], [-12] * 3)
