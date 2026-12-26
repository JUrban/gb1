from unittest import TestCase
from no_default_eval import account, comparison, rule


class Movement(TestCase):
    def test_tables(self):
        def event(i, rank, value):
            return account(1, dict(line=i, lm_text="a", text="b"), {i: (rank, ["a", "b", "c"])}, {i: value})
        rows = [event(1, 0, "b"), event(2, 1, "a"), event(3, 2, "b"), event(4, 1, "b")]
        rows.append(account(1, dict(line=5, lm_text="b", text="b"), {}, {}))
        self.assertEqual([r["move"] for r in rows], ["away", "back", "between", "same", "fixed"])
        result = comparison(rows, "forward", target="modified")
        self.assertEqual((result["rows"], result["gross_saved"], result["gross_cost"]), (5, 2, 1))
        with self.assertRaises(ValueError):
            event(1, 1, "d")

    def test_boundaries(self):
        good = dict(saved=5, gross_saved=10, gross_cost=5, page_wins=4, page_losses=3)
        calls = dict(prompt=80803, generated=2713, failed=0)
        self.assertTrue(rule(good, calls))
        for key, n in {"saved": 4, "page_wins": 3, "gross_cost": 6}.items():
            self.assertFalse(rule(dict(good, **{key: n}), calls))
        for key in calls:
            self.assertFalse(rule(good, dict(calls, **{key: calls[key]+1})))
