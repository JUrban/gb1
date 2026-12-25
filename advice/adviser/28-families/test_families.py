import unittest

import numpy as np

from families import best, build, edits, fit, novel, unit


class Family(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(
            edits("vertauschung")["vertauscht"], ("vertausch", ("ung", "t"))
        )
        self.assertEqual(edits("fragen")["frage"], ("frage", ("n", "")))
        self.assertEqual(edits("frage")["fragen"], ("frage", ("", "n")))
        self.assertNotIn("worte", edits("wort1"))
        self.assertFalse(edits("und"))

    def test_no_exact_answers(self):
        names = ["fragen", "frage", "sätze", "sätzen", "begriff", "fragen"]
        sources, peers, pairs = build(names)
        self.assertIn("frage", peers["fragen"])
        self.assertTrue(set(names).isdisjoint(sources))
        self.assertEqual(set(pairs["", "n"]), {"frage", "sätze"})

    def test_average_by_form(self):
        f = np.eye(2)
        b = fit(np.array(["frage", "frage", "fragen", "sätze"]), f[[0, 0, 1, 0]])
        i = b["rules"].index(("", "n"))
        np.testing.assert_allclose(b["delta"][i], [-1, 1])
        self.assertEqual(b["count"][i], 1)
        j = b["novel"].tolist().index("sätzen")
        self.assertAlmostEqual(novel(f, b, 0, 0)[1, j], 0)
        self.assertAlmostEqual(novel(f, b, 0.5, 0)[1, j], 2 ** (-0.5))
        self.assertLess(novel(f, b, -0.5, 0)[1, j], 0)

    def test_score(self):
        names = np.array(
            [
                "die",
                "frage",
                "frage",
                "fragen",
                "sätze",
                "axiom",
                "erfüllung",
                "erfüllt",
            ]
        )
        rng = np.random.default_rng(16)
        x = rng.normal(size=(len(names), 8))
        b = fit(names, x)
        q = rng.normal(size=(3, 8))
        for a in [-0.5, 0, 0.5]:
            check = np.empty((len(q), len(b["novel"])))
            for j, w in enumerate(b["novel"]):
                sims = []
                for word, change in b["donors"][w]:
                    k = b["rules"].index(change)
                    v = unit(x[names == word]) + a * b["delta"][k]
                    sims.append(
                        (unit(q) @ unit(v).T).max(1) + 0.01 * np.log1p(b["count"][k])
                    )
                check[:, j] = np.max(sims, axis=0)
            np.testing.assert_allclose(novel(q, b, a), check, atol=1e-8)
        np.testing.assert_array_equal(best(np.array([[0.91, 0.91, 0.92]]), 2), [[2, 0]])
