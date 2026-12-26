"""Independent evaluation of the finite grammar, reconstruction and measurement checks."""

import unittest
from itertools import product

import numpy as np

import edits57 as e
import ink57 as i
import scope57 as s


class Grouping(unittest.TestCase):
    def test_distinct_trees(self):
        for n, count in enumerate((1, 1, 2, 5, 14), 1):
            expressions = list(s.trees("A" * n))
            self.assertEqual(len(expressions), count)
            self.assertEqual(len(set(expressions)), count)

    def test_independent_truth_tables(self):
        # A postfix machine rather than recursive vector evaluation.
        def postfix(t):
            if isinstance(t, str):
                return t
            return postfix(t[0]) + postfix(t[1]) + "/"

        def evaluate(text, op, a, b):
            st = []
            for c in text:
                if c == "/":
                    y, x = st.pop(), st.pop()
                    st.append(op[int(x + y, 2)])
                else:
                    st.append(a if c == "A" else b)
            (answer,) = st
            return answer

        for word, op in product(s.LEAVES, s.TABLES):
            for t in s.trees(word):
                result = "".join(
                    evaluate(postfix(t), op, a, b) for a, b in product("01", repeat=2)
                )
                self.assertEqual(s.output(t, op), result)

    def test_simultaneous(self):
        report = s.run()
        self.assertEqual(report["all_assignments"], 800)
        self.assertEqual(report["root_patterns"], [(1, 2, 2, 1)])
        self.assertEqual(
            report["target_permutations_admitting_exact_solution"], [s.GOALS]
        )
        self.assertEqual(
            report["solutions"],
            [["1110", "(A/A)", "((A/B)/(A/B))", "((A/A)/(B/B))", "(A/(B/B))"]],
        )
        self.assertEqual(report["reported_long_never_root"], 0)
        self.assertEqual(report["right_associative"] + report["left_associative"], 0)

    def test_prediction_limits(self):
        rows = s.run()["rows"]
        for row in rows:
            self.assertEqual(row["without_target_operators"], ["1110"])
            self.assertEqual(row["without_target_with_observed_root"], [row["target"]])
        self.assertEqual([len(t["missing_all_letters"]) for t in rows], [1, 4, 2, 3])
        self.assertEqual(
            rows[-1]["missing_one_letter"], [["A"], ["A", "B"], ["A", "B"]]
        )


class Symbols(unittest.TestCase):
    def test_keep_scope(self):
        self.assertNotEqual(
            e.notation(r"A \big/ B/B", True), e.notation(r"A/B \big/ B", True)
        )
        self.assertEqual(
            e.notation(r"A \big/ B/B", True),
            e.notation(r"A {\Big \vert} B \vert B", True),
        )
        self.assertNotEqual(e.notation(r"A \vert B"), e.notation("A/B"))
        self.assertNotEqual(
            e.notation(r"\overline{A(x)}"), e.notation(r"\overline A(x)")
        )

    def test_case_script_and_subscripts(self):
        spellings = [r"F(x,y)", r"F_{(x,y)}", r"f_{(x,y)}", r"\mathfrak{F}_{(x,y)}"]
        self.assertEqual(len(set(map(e.notation, spellings))), 4)
        self.assertEqual(
            e.notation(r"\mathfrak{Ei}"), e.notation(r"\mathfrak E \mathfrak i")
        )
        self.assertNotEqual(e.notation(r"\mathfrak{Ei}"), e.notation("Ei"))
        self.assertNotEqual(
            e.notation(r"\overline{\mathfrak{Ei}}"),
            e.notation(r"\overline{\mathfrak E}\mathfrak i"),
        )
        self.assertEqual(e.notation(r"{\it Kg}(x)"), e.sym("Kg(x)"))

    def test_order_without_location(self):
        # Same stream, wrong slot. Never use joined content alone to place it.
        left = [(1, "$A$"), (4, "$B$"), (None, "$C$")]
        right = [(1, "$A B$"), (4, "$C$")]
        self.assertEqual(e.stream(left), e.stream(right))
        self.assertNotEqual(dict(left)[4], dict(right)[4])
        self.assertNotEqual(e.stream(left[::-1]), e.stream(right))

    def test_insertion_on_wrong_word(self):
        edits = [
            {"row": 3, "op": "formula", "where": "2", "text": "$x$", "cert": 75},
            {"row": 3, "op": "insert", "where": "after 3", "text": "$y$", "cert": 70},
        ]
        with self.assertRaises(ValueError):
            e.parts(edits, [2])

    def test_replay(self):
        result = e.score()
        self.assertEqual(result["paired_rows"], 128)
        self.assertEqual(
            result["by_original_mark"]["different"],
            {"all": 2, "both": 45, "three": 6, "first_only": 14},
        )
        self.assertEqual(
            result["one_mark_controls"],
            {"intact": 9, "swap": 0, "delete_first": 0, "delete_second": 0},
        )
        for table in result["by_row"].values():
            self.assertEqual(sum(table.values()), 128)


class Ink(unittest.TestCase):
    def test_span(self):
        arr = np.zeros((190, 200), bool)
        arr[65:124, 60:140] = True
        arr[71:73] = False
        self.assertEqual(i.span(arr, 100, 95, 4), 59)
        arr[73] = False
        self.assertEqual(i.span(arr, 100, 95, 4), 50)
        self.assertIsNone(i.span(np.ones_like(arr), 100, 95, 4))

    def test_unmeasured(self):
        self.assertIsNone(i.unique_extreme([2, None, 5], max))
        self.assertIsNone(i.unique_extreme([6, 6, 5], max))
        self.assertEqual(i.unique_extreme([6, 6, 5], min), 3)

    def test_translation(self):
        patch = np.full((60, 60), 200, np.uint8)
        patch[10:40, 10:16] = 60
        patch[15:19, 4:26] = 60
        a = i.features(patch, 0)
        b = i.features(np.roll(patch, 20, axis=1), 0)
        for distance in i.compare(a, b):
            self.assertAlmostEqual(distance, 0, places=5)
