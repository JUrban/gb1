import unittest

from replay98 import KEY, PAGES, SIDES, compare, read, replay


class CompleteScan(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(name=f"p{p:03d}", edge=e, crossing=0, whole=0)
                     for p in sorted(PAGES) for e in SIDES]
        self.survey = read(KEY / "survey.tsv")
        self.labels = read(KEY / "review.tsv")
        self.old = read(KEY / "crossing.tsv")

    def test_exact_gate(self):
        positive = {r["id"] for r in self.labels if r["label"] == "text"}
        cells = {(f"p{int(r['page']):03d}", r["edge"])
                 for r in self.survey if r["id"] in positive}
        yes, no = [], []
        for r in self.rows:
            if r["edge"] in ("top", "bottom"):
                (yes if (r["name"], r["edge"]) in cells else no).append(r)
        for r in yes[:12] + no[:28]:
            r["crossing"] = 100
        self.assertTrue(replay(self.rows)["passes"])
        no[28]["crossing"] = 100
        self.assertFalse(replay(self.rows)["passes"])
        yes[11]["crossing"] = 0
        self.assertFalse(replay(self.rows)["passes"])

    def test_whole_is_separate_and_ties_count(self):
        for r in self.rows:
            r["whole"] = 1
        result = replay(self.rows)
        self.assertFalse(result["passes"])
        self.assertEqual(result["all_ends"]["whole_only"]["total"], 238)
        self.assertEqual(result["without_pilot"]["last_text_including_ties"][1], 236)

    def test_partial_or_duplicate(self):
        for rows in [self.rows[:-1], self.rows[:-1] + self.rows[:1]]:
            with self.assertRaises(ValueError):
                replay(rows)

    def test_reserved_page(self):
        self.rows[0]["name"] = "p025"
        with self.assertRaises(ValueError):
            replay(self.rows)

    def test_incomplete_or_duplicate_key(self):
        for s, r, o in [(self.survey[1:], self.labels, self.old),
                        (self.survey, self.labels[:-1], self.old),
                        (self.survey, self.labels + self.labels[:1], self.old),
                        (self.survey, self.labels, self.old[:-1])]:
            with self.assertRaises(ValueError):
                compare(self.rows, s, r, o)
