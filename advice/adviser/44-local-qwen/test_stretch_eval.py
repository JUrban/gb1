from unittest import TestCase

from stretch_eval import account, comparison, rule


class Metrics(TestCase):
    def test_combine(self):
        row = dict(line=0, lm_text="a und b", text="a und d")
        choices = {0: (1, ["a und b", "c und d"])}
        new = account(1, row, choices, {0: "a und d"})
        self.assertTrue(new["new"])
        self.assertEqual(new["costs"], dict(first=1, forward=1, stretch=0))
        harmed = account(2, row, choices, {0: "c und b"})
        no_ref = account(3, dict(row, approx=True), choices, {0: "a und b"})
        delta = comparison([new, harmed, no_ref], "forward", [1, 2, 3])
        self.assertEqual((delta["page_wins"], delta["page_losses"], delta["pages_unscored"]), (1, 1, 1))
        self.assertEqual((delta["gross_saved"], delta["gross_cost"], delta["saved"]), (1, 1, 0))

    def test_reject(self):
        row = dict(line=0, lm_text="a", text="b")
        for choice in ({0: "a ¤"}, {}, {0: "a "}):
            with self.assertRaises(ValueError):
                account(1, row, {0: (0, ["a"])}, choice)
        self.assertEqual(comparison([], "forward")["saved"], 0)

    def test_thresholds(self):
        whole = dict(saved=5, page_wins=3, page_losses=2)
        usage = dict(prompt=121429, failed=0)
        self.assertEqual(rule(whole, dict(saved=2), usage), dict(advance=True, outside_promising=True))
        for bad in (dict(usage, prompt=121430), dict(usage, failed=1)):
            self.assertFalse(rule(whole, dict(saved=1), bad)["advance"])
        self.assertFalse(rule(dict(whole, page_losses=3), dict(saved=1), usage)["advance"])
