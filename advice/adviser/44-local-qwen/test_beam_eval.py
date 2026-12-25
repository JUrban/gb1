from unittest import TestCase
from beam_eval import inspect, qualifies


class Menus(TestCase):
    def test_tied(self):
        options = [["a"], ["x"], ["x", "z"], ["x", "w"]]
        counts, best = inspect(options, [0, 3], ["x"], ["x"], True)
        self.assertEqual((counts["cost"], best, counts["lost_exact_choice"]), (1, 1, 1))
        counts, best = inspect(options, [0, 3], ["x"], ["x", "v"], True)
        self.assertEqual((counts["any_best_rank_kept"], counts["first_best_rank_kept"]), (1, 0))
        self.assertEqual((counts["keeps_choice"], counts["lost_exact_choice"]), (0, 0))

    def test_unscored(self):
        counts, best = inspect([["a"]], [0], ["a"], [], True)
        self.assertEqual((counts["keeps_choice"], counts["scored_targets"], best), (1, 0, 0))

    def test_threshold(self):
        scores = dict(top=dict(errors=217), spread=dict(errors=213),
                      cover=dict(errors=211, better_pages=2, worse_pages=1, rows=334, keeps_choice=318))
        self.assertTrue(qualifies(scores))
        for k, v in (("errors", 212), ("better_pages", 1), ("keeps_choice", 317)):
            self.assertFalse(qualifies(dict(scores, cover=dict(scores["cover"], **{k: v}))))
