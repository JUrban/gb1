"""Synthetic cases and independent checks on the frozen reader packet."""

import csv
import json
import re
import unittest
from collections import Counter

import argument100 as t
import audit100 as a
import visible100 as v


def report(name):
    return json.loads((a.ROOT / "advice/adviser/100-copy" / name).read_text())


class Packet(unittest.TestCase):
    def test_distances_and_boundaries(self):
        pages = """## Page 1

    l02: $x + y$ wort ⟦2⟧ wort $z$ ⟦3⟧.
    l03: $◌$ ⟦4⟧

## Page 2

    l03: ⟦5⟧ [$a$ ?] ~~$b$~~
"""
        views = v.views(pages)
        self.assertEqual(views[2].closest, "$x + y$")
        self.assertEqual(views[3].closest, "$z$")
        self.assertEqual(views[4].right, ())
        self.assertEqual(views[5].left, ())
        self.assertEqual(views[5].right, ("$a$", "$b$"))
        with self.assertRaises(ValueError):
            v.views(pages.replace("⟦4⟧", "⟦2⟧"))

    def test_empty_control(self):
        self.assertTrue(v.eligible_empty("in dem ⟦1⟧ fall ist es richtig.", "⟦1⟧"))
        for s in (
            "in ⟦1⟧ dem fall ist es richtig.",
            "in dem ⟦1⟧ fall ist es.",
            "in dem ⟦1⟧ fall ist $a$ richtig.",
            "in dem ⟦1⟧ fall ist ⟦2⟧ richtig.",
        ):
            self.assertFalse(v.eligible_empty(s, "⟦1⟧"))

    def test_one_formula_only(self):
        key = tuple("P(x)")
        self.assertEqual(a.appearance(key, (key,)), "whole")
        self.assertEqual(a.appearance(key, (tuple("a=P(x)"),)), "inside")
        self.assertEqual(a.appearance(key, (tuple("P("), tuple("x)"))), "absent")
        self.assertEqual(a.appearance(key, (tuple("P(y)"),)), "absent")

    def test_offer(self):
        p = ("P",)
        x, y = tuple("P(x)"), tuple("P(y)")
        self.assertEqual(t.offer(p, [x, x], [y]), {"before": x, "after": y})
        self.assertEqual(t.offer(p, [p], [tuple("a=P(x)")]), {"after": x, "both": x})
        self.assertFalse(t.offer(x, [y], []))
        self.assertTrue(t.application(a.signs(r"$\varphi(n)$")))
        self.assertFalse(t.application(tuple("P(xy)")))

    def test_visibility_after_removing_a_target(self):
        text = """## Page 2

(the end of page 1, for the context)

    l10: $a$

    l01: $P(x)$ ⟦1⟧
    l02: $P$

(the beginning of page 3, for the context)

    l01: $z$
"""
        self.assertEqual(
            list(t.visible_trials(text, expected=1)),
            [
                (2, tuple("P(x)"), [("a",)], [("P",), ("z",)]),
                (2, ("P",), [("a",), tuple("P(x)")], [("z",)]),
            ],
        )

    def test_recount(self):
        # Rebuild visibility by splitting raw page sections at each literal place.
        text = (a.H91 / "pages.md").read_text()
        blocks = re.split(r"^## Page \d+$", text, flags=re.M)[1:]
        matches = re.compile(r"\$[^$\n]*\$")
        reader = {
            i: a.ma.kind_of(s)[1]
            for i, (s, _, _) in a.ma.read_answers(a.H91 / "opus/answers.tsv").items()
        }
        result = report("counts.json")["formulas"]
        totals = Counter()
        with (a.H91 / "places.tsv").open() as f:
            for item in csv.DictReader(f, delimiter="\t"):
                if item["kind"] != "formula taken out":
                    continue
                n = int(item["number"])
                mark = f"⟦{n}⟧"
                (block,) = [s for s in blocks if mark in s]
                key = a.lm.norm(item["key"])
                before, after = [
                    list(map(a.signs, matches.findall(s))) for s in block.split(mark)
                ]
                choices = before + after
                whole = key in choices
                inside = any(
                    any(value[j : j + len(key)] == key for j in range(len(value)))
                    for value in choices
                )
                category = "whole" if whole else ("inside" if inside else "absent")
                totals[category] += 1
                totals[category + "_hit"] += int(key == reader[n])
                totals["previous"] += int(bool(before) and before[-1] == key)
                totals["next"] += int(bool(after) and after[0] == key)
        for c in ("whole", "inside", "absent"):
            self.assertEqual(result["section/" + c]["n"], totals[c])
            self.assertEqual(
                result["section/" + c]["reader_correct"], totals[c + "_hit"]
            )
        for k in ("previous", "next"):
            self.assertEqual(result["all"].get(k + "_correct", 0), totals[k])

    def test_frozen(self):
        self.assertEqual(report("counts.json"), a.audit())
        stats = t.analyze()
        self.assertEqual(stats, report("argument.json"))
        for key in ["controls", "bare", "application"]:
            r = stats[key]
            for mode in ("before", "after", "both", "cautious"):
                self.assertEqual(
                    r[mode + "_correct"],
                    r["start_correct"] + r[mode + "_gain"] - r[mode + "_loss"],
                )
        self.assertEqual(stats["controls"]["start_correct"], 20)
        self.assertEqual(stats["bare"]["n"], 96)

    def test_publisher_regression(self):
        saved = report("fix.json")
        for name in ("archive", "synthetic"):
            x = saved[name]
            self.assertEqual(x["unchanged"], 10)
            self.assertTrue(x["control_scores_unchanged"])
            self.assertEqual(x["agree_on_letter"], name == "synthetic")
            self.assertEqual(x["different_sites"], ["p067_l01"])
            self.assertEqual(x["changed_reasons"], ["p067_l01"])
            self.assertIsNone(x["p067_l01"][1])
        for k, x in saved["point_pairs"].items():
            self.assertEqual(x["default"], x["pairs"] if k.endswith("own") else 0)


if __name__ == "__main__":
    unittest.main()
