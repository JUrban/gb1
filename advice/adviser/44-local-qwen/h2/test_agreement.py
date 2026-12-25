"""Enumerate every index matching on short lists, including repeated symbols."""
import itertools
import unittest

from agreement import ARMS, TARGET, PAGES, accepted, clean, measure, pair, required, select, tabulate


def brute(a, b):
    for n in range(min(len(a), len(b)), -1, -1):
        solutions = []
        for left in itertools.combinations(range(len(a)), n):
            for right in itertools.combinations(range(len(b)), n):
                indices = set(zip(left, right))
                if all(a[i] and a[i] == b[j] for i, j in indices):
                    solutions.append(indices)
        if solutions:
            return sorted(set.intersection(*solutions))


class Agreements(unittest.TestCase):
    def test_all_short_lists(self):
        items = [s for n in range(5) for s in itertools.product(("", "x", "y"), repeat=n)]
        for a in items:
            for b in items:
                self.assertEqual(required(a, b), brute(a, b), (a, b))

    def test_symbols(self):
        self.assertEqual(clean(r"\rightarrow"), clean("→"))
        a = list(map(clean, ("?", "y", " ")))
        self.assertEqual(select(a, a), {"forced": [("y",)], "identical": []})
        self.assertEqual(required(["x", "x", "z"], ["x", "z"]), [(2, 1)])

    def test_shift_before_scoring_wrap_and_input_validation(self):
        rows = [dict(page=p, row=i, arm=a, digest=f"{p}/{i}",
                     expressions=["x"] if (i == PAGES[p]-1 if a == "text" else i == 0) else [])
                for p in TARGET for i in range(PAGES[p]) for a in (*ARMS, "large")]
        result = pair(rows)
        k = (40, PAGES[40]-1)
        self.assertEqual(result["large"][k]["forced"], [])
        self.assertEqual(result["large_shift"][k]["forced"], [("x",)])
        empty = tabulate(result["large_shift"], {k: []}, "forced")
        self.assertEqual(empty["bands"]["empty"], {"rows": 1, "retained": 1})
        with self.assertRaises(ValueError):
            pair(rows[:-1])
        with self.assertRaises(ValueError):
            pair(rows+[rows[0]])
        rows[0]["digest"] = "other"
        with self.assertRaises(ValueError):
            pair(rows)

    def test_crossed_split(self):
        ref = ["X", "Y"*4]
        self.assertEqual([measure(ref, ref[::-1], limits)["exact"]
                          for limits in ((1, None), (1, 3), (4, 10), (11, None))], [1, 1, 1, 0])

    def test_gate(self):
        good = dict(bands={"4+": dict(exact=10, retained=11)},
                    pages={str(i)+"/4+": dict(exact=1) for i in range(3)})
        other = dict(bands={"4+": dict(exact=5)})
        self.assertTrue(accepted(good, other))
        good["bands"]["4+"]["retained"] = 12
        self.assertFalse(accepted(good, other))
        good["bands"]["4+"]["retained"] = 10
        other["bands"]["4+"]["exact"] = 6
        self.assertFalse(accepted(good, other))
        other["bands"]["4+"]["exact"] = 5
        del good["pages"]["0/4+"]
        self.assertFalse(accepted(good, other))


if __name__ == "__main__":
    unittest.main()
