"""Compare order-dependent clicks with word agreement."""
from unittest import TestCase
from rival_eval import CONDITIONS, orders


class TestOrders(TestCase):
    def test_decisions(self):
        actions = [("draft", "rival"), ("rival", "draft"), ("rival", "rival"), ("draft", "draft"),
                   ("unsure", "unsure"), ("rival", "unsure"), ("rival", "failed")]
        contests = {(1, i): {"i": 0} for i in range(len(actions))}
        call = dict(seconds=1, usage=dict(prompt_tokens=12, completion_tokens=5))
        rows = [dict(page=1, row=i, condition=arm, reverse=bool(rev), index=0, answer=a,
                     call=call if a != "failed" else None)
                for arm in CONDITIONS for i, pair in enumerate(actions) for rev, a in enumerate(pair)]
        chosen, stats = orders(rows, contests)
        for arm in CONDITIONS:
            self.assertEqual(chosen[arm], {(1, 2)})
            for field in ("always_A", "always_B", "incomplete", "both_rival", "both_draft",
                          "both_unsure", "one_unsure", "failed"):
                self.assertEqual(stats[arm][field], 1)
        for wrong in [rows[:-1], rows+rows[:1], [dict(rows[0], index=2)]+rows[1:]]:
            with self.assertRaises((ValueError, AssertionError)):
                orders(wrong, contests)
