"""Checks for the small conditional notation tests."""

import json
import re
import unittest
from hashlib import sha256
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import audit48 as audit
import expression48 as ex
import letters48 as letters
import transfer48 as transfer


class Reading(unittest.TestCase):
    def test_parser(self):
        self.assertIsNone(ex.parse(1, r"\unknown{A}"))
        x = ex.parse(1, r"\frA(A,B) \seq (Ex)\frB(x)")
        self.assertEqual(x.base, tuple("AABEB"))
        self.assertEqual(x.quant, {3})
        self.assertEqual(x.truth, ("fraktur", "plain", "plain", "plain", "fraktur"))
        self.assertEqual(ex.parse(1, r"FRA").base, tuple("FRA"))
        self.assertEqual(ex.parse(1, r"(EX)(EY)E").quant, set())
        self.assertEqual(ex.parse(1, r"(E\,y)").quant, {0})
        self.assertEqual(ex.parse(1, r"(\frE x)").quant, {0})

    def test_design(self):
        m = letters.manifest()
        all_keys = letters.public(m)
        self.assertEqual(len(all_keys), 46)
        self.assertEqual(sum(map(len, all_keys.values())), 76)
        self.assertEqual(len(letters.load()[0]), 166)
        self.assertTrue(
            set(m["targets"] + m["guide_pool"] + [25, 45, 64, 85, 91, 113])
            <= ex.EXCLUDED
        )
        more, counts = ex.extension()
        self.assertFalse(ex.EXCLUDED.intersection(x.page for x in more))
        self.assertEqual(len(more) + counts["unsupported"], counts["spans"])

    def test_second_tokenizer(self):
        expressions = []
        for p in range(1, 126):
            path = letters.ROOT / f"transcription/de/p{p:03d}.md"
            if p in ex.EXCLUDED or not path.exists():
                continue
            for tex in path.read_text().split("$")[1::2]:
                x = ex.parse(p, tex)
                if x is None:
                    continue
                key = re.sub(r"\\fr([A-Z])(?![a-zA-Z])", r"\\mathfrak{\1}", tex)
                self.assertEqual(
                    list(letters.capitals(letters.fnorm(key))),
                    list(zip(x.base, x.truth, strict=True)),
                )
                expressions.append(x)
        self.assertEqual(len(expressions), 490)

    def test_actual_rotations(self):
        for fn in (ex.h6, ex.extension):
            xs = [x for x in fn()[0] if len(x.base) > 1]
            for diff in (True, False):
                total = 0
                for g in transfer.groups(xs, lambda a: a.page):
                    runs = [
                        sum(
                            s != g[(i + j) % len(g)].truth[0]
                            for i, x in enumerate(g)
                            for s, n in zip(x.truth[1:], x.base[1:], strict=True)
                            if not diff or n != x.base[0]
                        )
                        for j in range(len(g))
                    ]
                    total += sum(runs) / len(runs)
                self.assertAlmostEqual(
                    total, ex.rotation(xs, diff)["mean_errors"], places=4
                )

    def test_style_prior_tie(self):
        def one(style):
            return letters.Letter(1, 0, 1, 1, "A", style)

        self.assertEqual(transfer.prior([one("fraktur"), one("plain")]), {"A": "plain"})
        self.assertEqual(transfer.prior([one("fraktur")]), {"A": "fraktur"})

    def test_groups(self):
        # Two occurrences in the first expression, two in the following one.
        items = [
            letters.Letter(1, 0, 1 + i // 2, 1, "A", t)
            for i, t in enumerate(["plain", "plain", "plain", "fraktur"])
        ]
        out = transfer.assess(items, {}, transfer.GROUPS["page_letter"])
        self.assertEqual(
            (out["checks"], out["unasked"]["n"], out["outside_first_expression"]["n"]),
            (1, 3, 2),
        )
        self.assertEqual(out["constant_oracle_errors"], 1)
        self.assertEqual(out["expected_errors_uniform_first"], 1.5)
        self.assertEqual(out["worst_extra_unasked_errors"], 1)

    def test_shifts(self):
        for a, b, c in product(["A", r"\frA"], repeat=3):
            xs = [
                ex.parse(1, a + " B"),
                ex.parse(1, b + r" \frA B"),
                ex.parse(1, c + r" \frB C A"),
            ]
            for different in (True, False):
                values = [
                    sum(
                        x.truth[i] != xs[(j + h) % 3].truth[0]
                        for j, x in enumerate(xs)
                        for i in range(1, len(x.base))
                        if not different or x.base[i] != x.base[0]
                    )
                    for h in range(3)
                ]
                r = ex.rotation(xs, different)
                self.assertEqual(r["actual_errors"], values[0])
                self.assertEqual(r["mean_errors"], round(sum(values) / 3, 4))

    def test_uniform_exemplar(self):
        for names in product(("plain", "fraktur"), repeat=5):
            items = [letters.Letter(1, i, 1, 1, "A", t) for i, t in enumerate(names)]
            r = transfer.assess(items, {}, transfer.GROUPS["page"])
            cost = [sum(choice != n for n in names) for choice in names]
            self.assertEqual(r["expected_errors_uniform_first"], sum(cost) / len(items))
            self.assertEqual(r["constant_oracle_errors"], min(cost))

    def test_quantifier_and_risk(self):
        xs = [ex.parse(1, r"(Ex)\frA\frB"), ex.parse(2, r"(Ex)(Ey)")]
        r = ex.score(xs, {}, role=True)
        self.assertEqual((r["n"], r["checks"], r["errors"]), (4, 1, 0))
        self.assertEqual(ex.score(xs, {}, common=True)["errors"], 1)
        self.assertEqual(ex.score(xs, {}, role=True, common=True)["errors"], 0)
        self.assertEqual(r["extra_errors_at_five_percent_including_checks"], 0.1)
        self.assertEqual(ex.risk(xs)["role"]["unasked_errors_at_five_percent"], 0.05)

    def test_notation_switch(self):
        # The same base letter occurs as head and argument on page 119.
        r = ex.score([ex.parse(119, r"\frA(A,B)")], {}, role=True)
        self.assertEqual(r["errors"], 2)
        self.assertEqual(r["expressions_with_error"], 1)


class Frozen(unittest.TestCase):
    def test_repair_and_counterexamples(self):
        refs = [
            r"\mathfrak{A}\to\mathfrak{B}",
            r"\mathfrak{A}(A,B)",
            r"\mathfrak{A}\to\mathfrak{B}",
            r"A",
        ]
        answers = [r"\mathfrak{A}\to B", refs[1], r"A\to B", "?"]
        r = audit.tally(refs, answers)
        self.assertEqual(
            [
                r[k]
                for k in (
                    "positions",
                    "eligible",
                    "exact",
                    "repaired",
                    "broken",
                    "possible_repairs",
                    "possible_without_change_signal",
                )
            ],
            [4, 3, 1, 1, 1, 2, 1],
        )
        self.assertIsNone(audit.alternatives(["SCA", "B", "C"]))
        self.assertIsNone(audit.alternatives(["A"]))
        self.assertEqual(
            audit.alternatives(["(", "E", "x", ")", "FRA", "B"])[0],
            ["(", "E", "x", ")", "FRA", "FRB"],
        )

    def test_synthetic_freeze(self):
        from marked_score import paired

        refs = letters.public(letters.manifest())
        # Compare the worker's own scorer with our extra counts. Mock private
        # projection and replay only. No private answers or network calls.
        rows = [
            {
                "page": p,
                "row": i,
                "arm": arm,
                "digest": ["same"],
                "expressions": values if arm == "brief" else ["?"] * len(values),
            }
            for (p, i), values in refs.items()
            for arm in ("brief", "sheet")
        ]
        expected = paired(rows, refs, {})
        with (
            TemporaryDirectory() as directory,
            patch("marked_score.score", return_value=expected),
            patch.object(letters.packet, "projection", return_value=([], refs)),
        ):
            dest = Path(directory)
            raw = json.dumps(rows).encode()
            (dest / "frozen.json").write_bytes(raw)
            (dest / "answers.sha256").write_text(sha256(raw).hexdigest())
            r = audit.audit(dest, dest, dest)
            self.assertEqual(r["brief"]["exact"], 76)
            self.assertEqual(r["brief"]["broken"], 0)
            self.assertEqual(r["sheet"]["exact_after"], 0)
            (dest / "frozen.json").write_bytes(raw + b" ")
            with self.assertRaisesRegex(ValueError, "changed"):
                audit.audit(dest, dest, dest)


if __name__ == "__main__":
    unittest.main()
