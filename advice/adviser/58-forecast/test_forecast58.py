import json
import re
import subprocess
import unittest
from itertools import product
from unittest.mock import patch

import blocks58 as blocks
import evaluate58 as score
import forecast58 as fc
import joins58 as joins
import occurrences58


class Forecast(unittest.TestCase):
    def test_repeated(self):
        self.assertEqual(fc.positions(["n", "n"], ["n"]), [(0,), (1,)])
        self.assertEqual(fc.positions(["n", "n"], ["n", "n"]), [(0, 1)])
        self.assertFalse(fc.positions(["n", "x"], ["x", "n"]))

    def test_live(self):
        self.assertEqual(fc.spans("~~$b$~~ [$a$?] $x$"), ["$a$", "$x$"])
        for p in (25, 45, 64, 85, 91, 113):
            with self.assertRaises(ValueError):
                fc.gap(p)

    def test_direction_and_exclusion(self):
        pair = fc.grams(("a", "x", "c")), fc.grams(("a", "b", "c"))
        with patch.object(
            fc,
            "inventory",
            return_value={0: fc.grams(("a", "x")), 1: pair[0], 2: fc.grams(("b",))},
        ):
            self.assertEqual(fc.support(1, 1, pair), (2, 1))
            self.assertEqual(fc.support(1, 1, pair, -1), (2, 0))
            self.assertEqual(fc.support(1, 1, pair, 1), (0, 1))
            self.assertEqual(fc.decision((0, 1), 2), "tie")

    def test_forecast_blob(self):
        saved = (fc.HERE / "forecasts.json").read_text()
        self.assertEqual(
            json.dumps(fc.report(), ensure_ascii=False, indent=2, sort_keys=True)
            + "\n",
            saved,
        )
        self.assertEqual(
            {(k, tuple(ids)) for k, ids, _ in fc.candidates() if len(ids) != 1},
            {((106, 9, 1), (1, 2))},
        )

    def test_support_sources(self):
        # The detached lower fraction is not the five-token cue.
        for k, _, (a, b, _) in fc.candidates():
            if k not in {(39, 17, 1), (66, 17, 2), (104, 15, 1)}:
                continue
            p, r, _ = k
            diff = fc.grams(fc.sym(b)) - fc.grams(fc.sym(a))
            n = 5 if p == 39 else 1
            self.assertEqual(
                {
                    i
                    for i, v in fc.inventory(p).items()
                    if i != r and any(len(t) >= n for t in v & diff)
                },
                {39: {16}, 66: {4, 6, 20, 23, 24, 25}, 104: {22}}[p],
            )


class Boundaries(unittest.TestCase):
    def test_split(self):
        self.assertEqual(blocks.stream(["$a$", "$b$"]), blocks.stream(["$a,b$"]))
        self.assertNotEqual(blocks.stream(["$a$", "$b$"]), blocks.stream(["$b,a$"]))
        self.assertNotEqual(blocks.stream(["$a$", "$b$"]), blocks.stream(["$a,a,b$"]))
        self.assertNotEqual(blocks.stream(["$a$", "$b$"]), blocks.stream(["$a_b$"]))

    def test_two_edits(self):
        for page, start, end, expected in [
            (87, 14, 14, ["00", "11"]),
            (104, 4, 5, ["00", "11"]),
            (78, 6, 7, ["00"]),
        ]:
            block = {"page": page, "rows": [start, end], "places": 2}
            masks = [
                "".join(map(str, k))
                for k, ok in blocks.subsets(block, blocks.challenges())
                if ok
            ]
            self.assertEqual(masks, expected)

    def test_quantifier_survives_insert(self):
        for reader in (0, 1):
            r = blocks.raw(78, reader)
            self.assertEqual(len(r[7]), 2)
            self.assertEqual(fc.sym(r[7][1]), fc.sym(fc.page(78)[7][0]))
            self.assertEqual(blocks.stream(r[6] + r[7]).count("E"), 2)
            self.assertNotIn("E", blocks.stream(r[6] + r[7][:1]))

    def test_independent_counterexample_counts(self):
        # Sets instead of the implementation's bit comparisons.
        def subsets(universe):
            return [
                {i for i, take in enumerate(bits) if take}
                for bits in product((0, 1), repeat=len(universe))
            ]

        counts = blocks.quantified()
        valid = 0
        failures = 0
        for n in range(1, 5):
            u = set(range(n))
            for a, b in product(subsets(u), repeat=2):
                if a <= b:
                    valid += 1
                    failures += bool(a) and b != u
                    self.assertTrue((a != u or b == u) and (not a or bool(b)))
        self.assertEqual((valid, failures), (counts["subset"], counts["some_to_all"]))
        self.assertEqual(counts["universal"] + counts["existential"], 0)

    def test_barbara(self):
        self.assertEqual(
            blocks.barbara(),
            {"both": [], "upper_only": [[1, 0, 0]], "lower_only": [[1, 1, 0]]},
        )

    def test_join(self):
        args = fc.sym("$100$"), fc.sym("$k$")
        old = fc.sym(r"$\sum_{m=1}\sum_{n=1}$")
        new = fc.sym(r"$\sum_{m=1}^{100}\sum_{n=1}^{k}$")
        self.assertEqual(len(list(joins.sites(old, new, args))), 1)
        for fragments in (args[::-1], args[:1], (), [()]):
            self.assertFalse(list(joins.sites(old, new, fragments)))
        self.assertFalse(list(joins.sites(old, new + ("x",), args)))

    def test_double_placement(self):
        # Two equal scripts can be inserted in two ways. Preserve both.
        self.assertEqual(
            len(list(joins.sites(fc.sym("a_i"), fc.sym("a_i_i"), [("i",)]))), 2
        )

    def test_worker_join(self):
        d = occurrences58.report()
        self.assertEqual((d["pages"], d["rows"], d["places"]), (53, 124, 191))
        ambiguous = [
            (v["page"], v["row"])
            for v in d["rows_with_repeated_voted_text"]
            if len(v["ordered_options"]) > 1
        ]
        self.assertEqual(ambiguous, [(106, 9)])
        self.assertEqual(d["p106_r09_worker_order"], ["collator", "never doubtful"])
        self.assertEqual(
            [
                i
                for i, c in d["p106_r09_collator_mark_cert"]
                if c == d["p106_r09_vote_cert"]
            ],
            [16],
        )

    def test_published_answers_and_final_text(self):
        rev = "41899a26acdafe31ccf3e172296354768bcae627"

        def git(*cmd):
            return subprocess.check_output(["git", *cmd], cwd=fc.ROOT).decode()

        names = git(
            "ls-tree", "-r", "--name-only", rev, f"{fc.DIR}/answers/scholar"
        ).splitlines()
        answers = {}
        final = {}
        for name in names:
            hit = re.search(r"/e\d+/page(\d+)\.formulas\.tsv$", name)
            if not hit:
                continue
            p = int(hit[1])
            self.assertIn(p, fc.PAGES)
            rows = json.loads(git("show", f"{rev}:{fc.DIR}/p{p:03}.json"))["rows"]
            final[p] = {int(r): fc.spans(v["text"]) for r, v in rows.items()}
            for line in git("show", f"{rev}:{name}").splitlines():
                if not line.strip():
                    continue
                key, act, answer, cert, *_ = line.split("\t")
                r, j = map(int, key[1:].split("."))
                self.assertNotIn((p, r, j), answers)
                answers[p, r, j] = act, fc.sym(answer), int(cert)
        _, places, _ = occurrences58.reconstruct()
        self.assertEqual(answers.keys(), places.keys())
        changes = set()
        for k, (old, _) in places.items():
            p, r, j = k
            new = fc.sym(final[p][r][j - 1])
            if new != fc.sym(old):
                changes.add(k)
                self.assertEqual(new, answers[k][1])
        self.assertEqual(changes, score.SWITCH | {(59, 9, 1)})
        for (p, r), items in blocks.challenges().items():
            for i, alt, _ in items:
                k = (p, r, i + 1)
                act, typed, cert = answers[k]
                if k in score.SWITCH | score.OTHER:
                    self.assertEqual(act, "change")
                    self.assertGreaterEqual(cert, 60)
                    self.assertEqual(typed == fc.sym(alt), k in score.SWITCH)
                else:
                    self.assertEqual(act, "keep")
        for j, conf in [(1, 93), (2, 82)]:
            self.assertEqual(answers[106, 9, j], ("keep", ("n",), conf))
        for p, r in ((39, 18), (59, 7), (59, 8)):
            self.assertEqual(final[p][r], fc.page(p)[r])

    def test_outcomes(self):
        t = score.table()
        self.assertEqual(len({k[:2] for k in t}), 29)
        self.assertEqual(
            {k for k in t if t[k]["worker_sign"] and t[k]["exact"]}, {(78, 7, 1)}
        )
        self.assertTrue(all(t[k]["prediction"] == "rival" for k in score.SWITCH))
        self.assertEqual(score.score(t, "prediction")["counts"]["tie"]["other"], 1)
        self.assertEqual(
            {(x["page"], x["from_row"]) for x in joins.report()["links"]},
            {(39, 18), (59, 7)},
        )


if __name__ == "__main__":
    unittest.main()
