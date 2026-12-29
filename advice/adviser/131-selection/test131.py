"""Regression checks for the H113 denominator audit and its independent replay."""

import json
import unittest
from collections import Counter

import replay131 as replay
import selection131 as audit


class Selection(unittest.TestCase):
    def test_duplicate_copies(self):
        self.assertTrue(audit.marked("[$a$?] [$a$?]", "$a$"))
        self.assertFalse(audit.marked("$a$ [$b$?] $a$", "$a$"))
        for text in ["[$a$?] $a$", "[$b$?]"]:
            with self.assertRaises(ValueError):
                audit.marked(text, "$a$")

    def test_public_versions(self):
        old, low = audit.table(audit.OLD)
        current, agreed = audit.table(audit.NOW)
        self.assertEqual(
            [audit.rate(g) for g in (old, low, current, agreed)],
            ["69/146", "31/46", "56/112", "30/49"],
        )
        changes = Counter(agreed) - Counter(low)
        self.assertEqual(
            sorted(x.address for x in changes.elements()),
            [(49, 31), (49, 31), (58, 24), (58, 25)],
        )
        self.assertEqual(
            [x.address for x in (Counter(low) - Counter(agreed)).elements()], [(35, 13)]
        )

    def test_individual_marks(self):
        checks = list(audit.classify(audit.table(audit.NOW)[1]))
        self.assertEqual(
            Counter((row, place, x.hit) for x, row, place in checks),
            {
                (True, True, False): 15,
                (True, False, True): 3,
                (False, False, True): 27,
                (False, False, False): 4,
            },
        )
        self.assertEqual(
            sorted(x.address for x, r, _ in checks if r and x.hit),
            [(11, 15), (19, 8), (36, 26)],
        )
        missing = Counter(
            (x.page, x.row, x.text) for x, r, _ in checks if not r and not x.hit
        )
        acts = audit.snapshot(audit.NOW, audit.ANS / "scholar/edition_score.json")
        bars = Counter(
            (t["page"], t["row"], t["first"])
            for t in acts
            if t["act"].startswith("the bar is the ruled line of the inference")
        )
        self.assertFalse(missing - bars)

    def test_no_borrowing_same_sign(self):
        a = [(0, ("x",), "$x$", 1), (1, ("x",), "$x$", 16)]
        self.assertEqual(replay.equal_pairs(a, a[1:]), {1})
        self.assertEqual(replay.equal_pairs(a, a[:1]), {0})

    def test_rebuild(self):
        rows, skipped, total, cases = replay.replay(replay.readers())
        self.assertEqual((rows, skipped, total), (124, [(116, 2)], 190))
        self.assertEqual(
            Counter(x for x in cases if x.cert < 80), Counter(audit.table(audit.OLD)[1])
        )
        self.assertEqual(
            [(a, b) for _, a, b in replay.strata(cases)],
            [
                ("31/46", "24/25"),
                ("20/32", "13/14"),
                ("11/14", "15/16"),
                ("6/6", "7/7"),
                ("10/10", "10/10"),
            ],
        )
        self.assertEqual([x.cert for x in cases if x.address == (106, 9)], [90, 65])

    def test_control_screen(self):
        paths = replay.readers()
        self.assertFalse(audit.gaps.TEST.intersection(paths))
        counts, batches, addresses, found = replay.screen(paths)
        self.assertEqual(
            counts, {"rows_checked": 205, "formula_edits": 142, "spans": 146}
        )
        self.assertEqual(len(addresses), 87)
        self.assertEqual(batches, {"pilot": 15, "wave1": 50, "wave2": 22})
        self.assertEqual(found, [(104, 22, "formula", 65, False)])
        fresh = {
            (t["page"], t["row"])
            for t in json.loads((audit.ANS / "third/rows.json").read_text())
            if t["kind"] == "transcribed"
        }
        self.assertFalse(fresh.intersection(addresses))


if __name__ == "__main__":
    unittest.main()
