"""Synthetic checks of information flow, registration, sampling and scoring."""

from unittest import TestCase

import numpy as np

import compare89 as check
import forecast89 as f
import report89 as report
import samples89 as s


def mark():
    a = np.zeros((56, 64), np.float32)
    a[0:12, 28:40] = 1
    a[10:18, :64] = 1
    a[13:50, 51:59] = 1
    a[47:, 45:53] = 1
    return a


class Forecast(TestCase):
    def test_registration(self):
        bank = f.templates(mark())
        q = f.blurred(f.place(bank[64], 46, 3, -2))
        result = f.fit(q, bank)
        self.assertEqual((result.width, result.dx, result.dy), (64, 3, -2))
        self.assertAlmostEqual(result.cosine, 1, places=5)
        old, _ = f.predict(len(q), bank, result)
        np.testing.assert_array_equal(q, old)

    def test_hidden_stroke(self):
        a = mark()
        b = a.copy()
        b[38:] = 0
        b[38:, 21:29] = 1
        view, pos = f.query_view(a[:38])
        banks = [f.templates(i) for i in (a, b)]
        fits = [f.fit(view, bank) for bank in banks]
        self.assertEqual(fits[0], fits[1])
        for truth, correct in ((a, 0), (b, 1)):
            tail = f.reveal(truth[38:], pos)
            scores = [
                f.score(view, tail, bank, chosen)
                for bank, chosen in zip(banks, fits, strict=True)
            ]
            self.assertEqual(scores[correct]["sse"], 0.0)
            self.assertLess(
                scores[1 - correct]["complete"], scores[correct]["complete"]
            )
            self.assertGreater(scores[1 - correct]["sse"], 0.0)

    def test_reference_page(self):
        labels = {
            "010.02.01": "regelung",
            "010.02.04": "regelung",
            "002.10.02": "regelung",
            "010.05.08": "regeln",
            "012.01.01": "regeln",
            "023.03.04": "formeln",
            "084.20.01": "umformung",
            "070.03.01": "deutung",
        }
        self.assertEqual(f.pools(labels, "010.02.01"), (["002.10.02"], ["012.01.01"]))
        with self.assertRaises(ValueError):
            f.pools(labels, "084.20.01")

    def test_sampling(self):
        pages = s.inventory()
        self.assertFalse(set(pages) & (s.edge.RESERVED | {68}))
        self.assertEqual(
            [p for p in pages if any(w == "umformung" for _, w, b in pages[p])], [84]
        )
        with self.assertRaises(ValueError):
            s.words(({"page": 68}, []))

    def test_averaging(self):
        def case(word, a, b):
            return dict(
                word=word, same={"cosine": a, "sse": a}, other={"cosine": b, "sse": b}
            )

        group = [case("alpha", 2, 1)] * 6 + [case("beta", 1, 2), case("beta", 1, 1)]
        self.assertEqual(report.metrics(group, "cosine"), 0.625)
        self.assertEqual(report.metrics(group, "sse"), 0.375)

    def test_cut_does_not_leak(self):
        top = mark()[:38]
        low = mark()[38:]
        for trimmed in (False, True):
            a, t = check.viewed(top, low, trimmed)
            b, u = check.viewed(top, low[:, ::-1], trimmed)
            np.testing.assert_array_equal(a, b)
            self.assertTrue(check.right_ink(t))
            self.assertFalse(check.right_ink(u))
            self.assertFalse(check.right_ink(np.zeros_like(t)))

    def test_controls_replay(self):
        tile = mark()
        v, t = check.viewed(tile[:38], tile[38:])
        bank = f.templates(tile)
        obs = dict(id="001", **f.score(v, t, bank, f.fit(v, bank)))
        r = check.interventions({"001": tile}, obs, v, t)
        self.assertGreater(r["complete"], r["mirror"])
        self.assertGreater(r["complete"], r["blank"])
        with self.assertRaises(ValueError):
            check.interventions({"001": tile}, {**obs, "dx": 4}, v, t)
