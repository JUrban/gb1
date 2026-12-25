import unittest
from collections import Counter
from itertools import permutations

import numpy as np

import collision43 as signs
import context43 as ctx
import prefix43 as logic
import reader43 as photos


class Context(unittest.TestCase):
    def setUp(self):
        self.folds = {1: 0, 2: 0, 3: 1, 4: 2}

    def test_boundaries(self):
        self.assertEqual(
            list(ctx.segments({2: "eine", 4: "Zahl", 5: "sei"})),
            [["eine"], ["zahl", "sei"]],
        )
        self.assertEqual(ctx.context(["a", "b", "c"], 2, -1, 2), ("b", "a"))
        self.assertEqual(ctx.context(["a", "b", "c"], 1, 1, 2), ())

    def test_exclusions(self):
        pages = set(ctx.page_folds())
        self.assertFalse(pages & set(ctx.RESERVED))
        self.assertFalse(
            any(ctx.keep(k) for k in ((32, 1), (33, 1), (58, 1), (59, 1), (22, 20)))
        )
        self.assertFalse(
            {
                int(k.split(".")[0])
                for k in list(photos.STARTS) + list(photos.FREI) + photos.EVIDENCE
            }
            & ctx.RESERVED
        )
        with self.assertRaises(ValueError):
            ctx.train([(25, ["x"])], {25: 0}, 1)

    def test_page_votes(self):
        pair = ["eine", "zahl"]
        rows = [(1, pair)] * 4 + [(3, pair)]
        query = ["einer", "zahl"]

        def vote(ex):
            return ctx.proposals(ctx.train(ex, self.folds, 1), query, (1,), 1)

        changes, offers, _ = vote(rows)
        self.assertFalse(changes)
        self.assertIn("eine", offers[0])
        self.assertEqual(
            vote(rows + [(2, pair), (3, query)])[0], {0: ("eine", {1: [1, 2]})}
        )
        self.assertFalse(vote(rows + [(2, pair), (4, query)])[0])

    def test_reversed_training(self):
        rows = [(i, ["eine", "zahl"]) for i in (1, 2)]
        bank = ctx.train(rows, self.folds, 1, True)
        self.assertFalse(ctx.proposals(bank, ["einer", "zahl"], (1,), 1)[0])
        self.assertEqual(
            ctx.proposals(bank, ["zahl", "einer"], (-1,), 1)[0][1][0], "eine"
        )

    def test_competing_and_veto(self):
        yes = (set(), {1, 2})
        no = ({3, 4}, set())
        self.assertEqual(
            ctx.decide({"freien": {-1: yes, 1: yes}}, (-1, 1))[:2], ("freien", "change")
        )
        self.assertEqual(
            ctx.decide({"freien": {-1: yes, 1: no}}, (-1, 1))[:2], (None, "conflict")
        )
        self.assertEqual(
            ctx.decide({"freien": {-1: yes}, "freier": {1: yes}}, (-1, 1))[:2],
            (None, "competing"),
        )

    def test_no_chain(self):
        examples = [
            (p, w) for w in [["eine", "formeln"], ["eine", "formel"]] for p in (1, 2)
        ]
        bank = ctx.train(examples, self.folds, 1)
        self.assertEqual(
            ctx.proposals(bank, ["einer", "formeln"], (-1, 1), 1)[0],
            {0: ("eine", {1: [1, 2]})},
        )

    def test_global_alignment(self):
        tally = Counter()
        ctx.judge(
            ["a"],
            ["b", "b"],
            (1, 1),
            {0: ("a", {}), 1: ("a", {})},
            {0: {"a"}, 1: {"a"}},
            tally,
            None,
        )
        self.assertEqual(tally["help"], 2)
        self.assertEqual(
            (tally["saved"], tally["seen_oracle"], tally["voted_oracle"]), (1, 1, 1)
        )


class Shapes(unittest.TestCase):
    def test_slopes(self):
        self.assertEqual(signs.slope(np.eye(10), 0.2), 1)
        self.assertEqual(signs.slope(np.ones((2, 10)), 0.25), 0)
        with self.assertRaises(ValueError):
            signs.slope(np.zeros((2, 10)), 0.25)

    def test_ranks(self):
        k = np.array([[1, 3, 1], [1, 4, 1], [2, 3, 0], [2, 3, 1], [2, 2, 1]])
        x = np.array([[1, 0], [1, 0], [1, 0], [0, 1], [0.8, 0.6]])
        d = signs.ranks(k, x, 0, 3)
        self.assertEqual(d["other_pages"], [2, 2])
        self.assertEqual(d["row"], [1, 1])
        with self.assertRaises(ValueError):
            signs.ranks(k, x, 0, 1)


class Quantifiers(unittest.TestCase):
    def test_capture(self):
        cases = signs.counterexamples()
        self.assertIn([1, 1, True, False], cases["implies_all"])
        for failures in cases.values():
            self.assertTrue(failures)
            self.assertTrue(all(a in (1, 2) for a, _, _, _ in failures))

    def test_exact_orders(self):
        check = logic.check()
        for perm in permutations("xyuz"):
            order = "".join(perm)
            wrong = int(order.index("y") < order.index("x")) + int(
                order.index("z") < order.index("u")
            )
            self.assertEqual(check[order]["errors"], [0, 18, 32][wrong])
            if wrong:
                c = check[order]["first"]
                self.assertNotEqual(
                    logic.original(c["b"], c["c"]), logic.prenex(order, c["b"], c["c"])
                )
        self.assertEqual(
            [check[o]["errors"] for o in ("or", "arrow", "and")], [0, 90, 144]
        )

    def test_equal_predicates(self):
        for a in range(16):
            self.assertEqual(logic.original(a, a), logic.shared(a, a, "or"))
        self.assertFalse(logic.original(9, 9))
        self.assertTrue(logic.original(0, 0))
