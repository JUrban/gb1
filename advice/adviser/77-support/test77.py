"""Invariants for the H62 comparison and exploratory retrieval replay."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exposure77 as e
import parallel77 as p
import support77 as s


class TestMatch(unittest.TestCase):
    def test_tristate(self):
        self.assertEqual(
            [s.vote(v) for v in ("No, because", "not decided", "YES.", "-")],
            ["no", "undecided", "yes", "undecided"],
        )
        self.assertEqual(
            s.judge(["S1", "yes", "-", "no", "in part"]),
            s.Judgment("no", "yes", "part"),
        )
        self.assertEqual(
            s.source(
                ["S2", "-", "-", "on the page, read anew", "lemma", "by hand and K02"]
            ),
            s.Step("page", "program", True, True),
        )

    def test_join(self):
        with tempfile.TemporaryDirectory() as d:
            ans, ref = (Path(d) / n for n in ("answers", "reviews"))
            a, b = (root / "readers/g01/steps.tsv" for root in (ans, ref))
            for f in (a, b):
                f.parent.mkdir(parents=True)
            a.write_text(
                "S1\t-\tPRIVATE\ton the page\t-\tby hand\nS2\t-\tPRIVATE\tsupplied\t-\tnot checked\n"
            )
            line = "S2\tno\tPRIVATE\tno\t-\n"
            b.write_text(line + "S1\tyes\tPRIVATE\tyes\tyes\n")
            result = s.diagnostics(s.align(ans, ref))
            self.assertEqual(result["source"]["supplied"]["unsupported"], 1)
            self.assertNotIn("PRIVATE", json.dumps(result))
            for bad in (line, line + line, "", "junk"):
                b.write_text(bad)
                with self.assertRaises(ValueError):
                    s.align(ans, ref)

    def test_published(self):
        result = s.published()
        self.assertEqual(result, json.loads((HERE / "counts.json").read_text()))
        for year, n, fail, both in [("1927", 121, 25, 3), ("2930", 105, 5, 2)]:
            r = result[year]["sonnet"]
            self.assertEqual(r["questions"], 6)
            self.assertEqual(result[year]["paired"]["unsupported"]["both"], both)
            for field in [
                "claim",
                "location",
                "check",
                "source",
                "source_location",
                "source_check",
                "principle",
                "read_anew",
            ]:
                self.assertEqual(sum(t["n"] for t in r[field].values()), n)
                self.assertEqual(sum(t["unsupported"] for t in r[field].values()), fail)
        self.assertEqual(
            result["1927"]["sonnet"]["placed_page"]["rejected_by_claim"],
            {"yes": 5, "no": 2, "undecided": 5},
        )
        pool = result["left_1927_right_2930"]["source_mix"]["pool"]
        self.assertAlmostEqual(
            pool["gap_pp"], sum(pool["contribution_pp"].values()), delta=0.002
        )

    def test_bounds(self):
        # For a fixed allocation total, the extreme weights are page and supplied.
        result = s.published()["bounds_1934"]
        self.assertEqual(result["allocations"], 120 - 3)
        self.assertEqual(
            result["standardized_1934_pct"],
            [round(100 * 14 / 121 * x / y, 3) for x, y in [(55, 90), (57, 72)]],
        )


class TestParallel(unittest.TestCase):
    def test_spans(self):
        self.assertEqual(
            e.span("p90 r01–r02,r02; p92 r05"), {(90, 1), (90, 2), (92, 5)}
        )
        for bad in ("p25 r01", "p90 r02-r01", "p90 r01 prose", "p90 r01; p91 r02"):
            with self.assertRaises(ValueError):
                e.span(bad)

    def test_exposure(self):
        r = e.inspect()
        self.assertEqual(r, json.loads((HERE / "exposure.json").read_text()))
        self.assertEqual([r["all"][k] for k in ("M", "MT", "T")], [20, 13, 12])
        self.assertEqual(sum(r[k]["paired"] for k in ("g03", "g04", "g06")), 0)
        self.assertEqual(r["g01"]["affected_steps_final"], 4)

    def test_mask(self):
        rows = {(90, 18): ("T", p.PROBES[90, 18]), (92, 17): ("T", p.PROBES[92, 17])}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "mock.tsv"
            p.write(path, rows, mask=(90, 18))
            self.assertNotIn(p.PROBES[90, 18], path.read_text())
            self.assertIn(p.PROBES[92, 17], path.read_text())
        self.assertEqual(len(p.tasks()), 16)
        self.assertEqual(p.rank([(90, 2), (90, 18)], {(90, 18)}), 2)
        self.assertIsNone(p.rank([(90, 2)], {(90, 18)}))
        self.assertNotIn((91, 1), p.windows([(90, 99)]))

    def test_replay(self):
        r = p.run()
        self.assertEqual(r, json.loads((HERE / "parallel.json").read_text()))
        for label in ("edition", "ref", "strict", "first"):
            for k in ("90.18", "92.17"):
                scope = r[label]["scope"]
                self.assertEqual(scope[k]["exact"], 2)
                self.assertIsNone(scope[k + "_masked"]["exact"])
                self.assertTrue(scope[k + "_masked"]["previous_window_hit"])


if __name__ == "__main__":
    unittest.main()
