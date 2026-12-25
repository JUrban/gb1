import unittest

import numpy as np

from families import fit, unit
from slots import adjusted, choices, donor_prior, opportunities, rate


class Slots(unittest.TestCase):
    def test_denominator(self):
        names = {"frage", "fragen", "menge", "mengen", "erfüllung", "erhaltung"}
        t, h = opportunities(names)
        change = ("", "n")
        self.assertEqual(h[change, "e"], 2)
        self.assertEqual(t[change, "e"], 2)
        self.assertEqual(h[change, "ng"], 0)
        self.assertEqual(t[change, "ng"], 2)
        self.assertGreater(rate("frage", change, t, h), rate("erfüllung", change, t, h))

    def test_scoring(self):
        rng = np.random.default_rng(16)
        labels = np.array(
            ["frage", "fragen", "erfüllt", "erfüllung", "menge", "menge", "menger"]
        )
        x = rng.normal(size=(len(labels), 10))
        q = rng.normal(size=(4, 10))
        b = fit(labels, x)
        t, h = opportunities(set(labels))
        for a in [0, 0.5]:
            got = adjusted(q, b, donor_prior(b), a)
            for i, w in enumerate(b["novel"]):
                opts = []
                for s, c in b["donors"][w]:
                    p = rate(s[: len(s) - len(c[0])], c, t, h)
                    z = unit(x[labels == s]) + a * b["delta"][b["rules"].index(c)]
                    opts.append((unit(q) @ unit(z).T).max(1) + 0.02 * np.log(p))
                np.testing.assert_allclose(got[:, i], np.max(opts, axis=0), atol=1e-8)

    def test_budget(self):
        five = list("abcde")
        out = dict(choices(five, list("xyzvw"), [9, 8, 7, 6, 5], [11, 10, 4, 3, 2]))
        self.assertEqual(out["protected"], list("abcdx"))
        self.assertEqual(out["merged"], list("xyabc"))
        out = dict(choices(five, list("xyzvw"), [9, 8, 7, 6, 5], [5, 4, 3, 2, 1]))
        self.assertEqual(out["protected"], five)
