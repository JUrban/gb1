import unittest

from recurrence import counterexample, report


class Readings(unittest.TestCase):
    def test_derivation(self):
        for i, j in [("a", "a"), ("b", "b")]:
            self.assertIsNone(counterexample("f((y))", i, j, bound=20))
        for i, j in [("a", "b"), ("b", "a")]:
            self.assertEqual(counterexample("f((y))", i, j)["b"], 1)

    def test_nested(self):
        r = counterexample("f(f(y))", "b", "b")
        self.assertEqual([r[k] for k in ("a", "y", "left", "right")], [0, 0, 0, 1])

    def test_ambiguity(self):
        result = report()
        self.assertEqual(len(result["tests"]), 16)
        self.assertEqual(len(result["equations_only"]), 2)
        self.assertEqual(result["require_free_multiplier"], [["f((y))", "b", "b"]])

    def test_constant_increment(self):
        # The successor of the value passes addition. A zero multiplier separates it.
        for i in "ab":
            for j in "ab":
                self.assertEqual(
                    counterexample("(f(y))", i, j),
                    {
                        "case": "multiplication",
                        "a": 0,
                        "b": 0,
                        "y": 0,
                        "left": 1,
                        "right": 0,
                    },
                )
