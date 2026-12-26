"""Small checks for the public 1929/30 trial. No external books required."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import books75
import parallel75 as p
import prepare75 as host
import replay75 as replay
import scope75 as scope


class TestPassages(unittest.TestCase):
    def test_skip_before_reading(self):
        seen = []

        def fake(n):
            seen.append(n)
            return [
                (1, "T", "public", ["note"]),
                (2, "–", "unavailable", []),
                (3, "M", "provisional", []),
            ], ["comment"]

        with patch.object(host.loop, "edition_rows", fake):
            pages = host.rows()
        self.assertFalse(set(seen) & {25, 45, 64, 85, 91, 113})
        self.assertEqual(len(seen), 119)
        self.assertEqual(pages[1], {1: ("T", "public"), 3: ("M", "provisional")})
        with self.assertRaises(ValueError):
            p.prompt(25, 1, [], pages)

    def test_answer_columns_never_enter_query(self):
        rows = {3: {1: ("T", "Kapitel"), 2: ("M", "Stelle"), 4: ("T", "later")}}
        fields = ["1", "r02.8", "argument→ink", "Look at p. 6?"]
        q = p.prompt(3, 1, fields, rows)
        record = fields + ["p. 25 p. 3 p. 6 page 19 page 21", "open"]
        self.assertEqual(q, p.prompt(3, 1, record, rows))
        self.assertEqual(q.context, "Kapitel Stelle")
        self.assertEqual(replay.target(q, record), 19)
        self.assertIsNone(p.prompt(3, 2, ["1", "r02", "ink→argument", "?"], rows))

    def test_stage_two(self):
        sample = [
            "S1\t-\tproof\tsupplied\t-\tsecret",
            "S2\tp002\trule\ton the page\tchoice\tsecret",
            "S3\t-\tdone\ton the page\t-\tsecret",
        ]
        self.assertEqual(
            [q.question for q in p.step_queries(sample, (1,))], ["proof", "rule choice"]
        )

    def test_book_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / Path(books75.SOURCES["Russell"][0]).name).write_text("Changed")
            with self.assertRaises(ValueError):
                books75.read(tmp, "Russell")

    def test_scoped_search(self):
        ms = p.Index(p.Passage("Bernays", i, "r01", "lemma") for i in [3, 3, 7, 9, 10])
        self.assertEqual(
            [d.page for d in ms.search("Hilfssatz", exclude=(7, 9))], [3, 10]
        )
        self.assertFalse(ms.search("~~Hilfssatz~~"))
        self.assertEqual(p.neighbors((24, 26))[:2], [23, 27])

    def test_independent_laws(self):
        raw = r"*1·23. $\(\vdash (\exists x).\phi x.\psi x.\supset:(\exists x).\phi x:(\exists x).\psi x\)$"
        self.assertEqual(
            list(p.pm_laws({"p.9": raw})),
            [("E", "&", "merged", "implies", "separate", "p.9", "*1·23")],
        )
        self.assertFalse(list(p.pm_laws({"p.9": raw.replace("psi x", "psi z")})))
        self.assertEqual(scope.failures(2, "E", "&")["separate only"], 2)
        self.assertEqual(scope.failures(2, "U", "|")["merged only"], 2)
        self.assertFalse(sum(scope.failures(2, "E", "|").values()))
        self.assertFalse(sum(scope.failures(2, "U", "&").values()))

    def test_lookahead_and_reference_removed(self):
        rows = host.rows()
        ms = p.Index(p.manuscript(rows))
        q = next(q for q, c in host.logs(rows) if q.key == "097.5")
        self.assertNotIn(
            74, [d.page for d in ms.search(q.question, q.context, q.exclude)]
        )
        hits = [
            (why, docs[0].page)
            for why, _, docs in p.leads(q, rows, ms)
            if why.startswith("Possible")
        ]
        self.assertEqual(len(hits), 1)
        self.assertIn("p.98", hits[0][0])
        self.assertEqual(hits[0][1], 74)
        self.assertFalse(any(why.startswith("Possible") for why, _ in p.probes(q, {})))
        g = next(q for q in host.agenda() if q.key == "g07")
        self.assertEqual(
            [d.page for d in ms.search(g.question, exclude=g.exclude)][:2], [98, 95]
        )

    def test_finite_controls(self):
        counts = scope.compare(2)
        self.assertEqual(counts["cases"], 64)
        self.assertEqual(counts["98 false"], 0)
        self.assertGreater(counts["schema false"], 0)
        self.assertEqual(counts["merge error"], 0)
        self.assertEqual(counts["swapped error"], 0)
        self.assertEqual(counts["and error"], 24)


if __name__ == "__main__":
    unittest.main()
