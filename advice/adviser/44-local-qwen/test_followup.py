import unittest
from fold1 import qualifies, prepared, bootstrap
from select_row import options


class FollowupTests(unittest.TestCase):
    def test_pilot_requires_both_conditions(self):
        def stages(total, saved):
            return {"stages": {"first": {"word_errors": {"total": total}},
                               "strict": {"word_errors": {"total": total-saved}}}}

        def pilot(gains):
            pages = [30, 53, 89, 118]
            return dict(pages=pages, overall=dict(rows=61, reference_tokens=420, **stages(76, sum(gains))),
                        per_page={str(p): stages(19, g) for p, g in zip(pages, gains, strict=True)})

        self.assertTrue(qualifies(pilot([4, 4, 0, 0])))
        self.assertFalse(qualifies(pilot([7, 0, 0, 0])))
        self.assertFalse(qualifies(pilot([5, 2, 0, 0])))
        self.assertFalse(qualifies(pilot([9, 0, 0, -1])))

    def test_reference_fields_are_ignored(self):
        rows = [dict(line=0, greedy="ein wort", lm_text="ein wert", spec="T", text="HIDDEN",
                     evidence={"text": "HIDDEN"}, nbest=[dict(text="ein wort", reference="HIDDEN")])]
        displayed = prepared(8, rows)
        self.assertNotIn("HIDDEN", displayed)
        self.assertEqual(options(displayed), {1: "ein wert", 2: "ein wort"})
        with self.assertRaises(ValueError):
            options(displayed.replace("alt 2", "alt 5"))

    def test_paired_page_interval(self):
        self.assertEqual(bootstrap([2, 3], [20, 30]), [10, 10])
        self.assertEqual(bootstrap([0, 0], [20, 30]), [0, 0])
