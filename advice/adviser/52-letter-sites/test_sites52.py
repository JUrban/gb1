"""Small alignment enumeration, synthetic display controls and aggregate regressions."""

import itertools
import unittest
from collections import Counter
from functools import cache

import align52 as a
import audit52 as b
import folders52 as h
import packet52 as p


@cache
def traces(n, m):
    """All paths, represented by gap count and list of matched index pairs."""
    if min(n, m) == 0:
        return [(n + m, ())]
    return (
        [(d + 1, ij) for d, ij in traces(n - 1, m)]
        + [(d + 1, ij) for d, ij in traces(n, m - 1)]
        + [(d, (*ij, (n - 1, m - 1))) for d, ij in traces(n - 1, m - 1)]
    )


def brute(x, y):
    scores = [
        (d + sum(x[i] != y[j] for i, j in path), path)
        for d, path in traces(len(x), len(y))
    ]
    cost = min(v for v, _ in scores)
    optimum = [path for d, path in scores if d == cost]
    letters = [
        {(i, j) for i, j in path if x[i] in "AB" and y[j] in "AB"} for path in optimum
    ]
    different = [{(i, j) for i, j in path if x[i] != y[j]} for path in letters]
    same = [path - diff for path, diff in zip(letters, different, strict=True)]
    counts = [Counter((x[i], y[j]) for i, j in pairs) for pairs in different]
    bounds = {}
    for key in ("A", "B"), ("B", "A"):
        samples = [c[key] for c in counts]
        if max(samples):
            bounds[key] = (min(samples), max(samples))
    return (
        cost,
        len(optimum),
        set.union(*different),
        set.intersection(*different),
        set.intersection(*same),
        bounds,
    )


class Alignment(unittest.TestCase):
    def test_exhaustive(self):
        values = [s for size in range(5) for s in itertools.product("AB+", repeat=size)]
        self.assertEqual(len(values) ** 2, 14641)
        for x, y in itertools.product(values, repeat=2):
            t = a.analyse(x, y)
            self.assertEqual(
                (t.cost, t.paths, t.possible, t.forced, t.fixed_matches, t.bounds),
                brute(x, y),
                (x, y),
            )

    def test_fixed_count_but_no_fixed_site(self):
        t = a.analyse("AA", "B")
        self.assertEqual(t.bounds, {("A", "B"): (1, 1)})
        self.assertEqual(len(t.possible), 2)
        self.assertFalse(t.forced)

    def test_letter_types(self):
        t = a.analyse(("FRA", "+", "B"), ("A", "-", r"\phi"))
        self.assertEqual(t.forced, {(0, 0), (2, 2)})
        self.assertEqual(t.bounds, {("FRA", "A"): (1, 1), ("B", r"\phi"): (1, 1)})

    def test_pair_choice_ambiguous(self):
        t = a.analyse("AAB", "ABA")
        self.assertEqual(t.bounds, {("A", "B"): (0, 1), ("B", "A"): (0, 1)})
        self.assertFalse(t.forced)


def item(r, x, y):
    return b.Item(1, r, tuple(x), tuple(y), "$" + x + "$", "$" + y + "$", "test")


class Sites(unittest.TestCase):
    def test_only_comparison_rows(self):
        header = "| row | first reading (printed) | second reading |"
        row = r"| l10 | $B\|D=E$ | no formula typed at this place |"
        rows = list(b.table([row, header, "|---|---|---|", row, "", row]))
        self.assertEqual(rows, [(10, tuple("B|D=E"), (), "$B|D=E$", "")])
        with self.assertRaises(ValueError):
            list(b.table([header, "bad"]))
        with self.assertRaises(ValueError):
            b.edition_file("../pages.json")

    def test_mask_only_one_occurrence(self):
        items = [item(1, "A+A=B", "A+B=B")]
        data = [a.analyse(f.x, f.y) for f in items]
        labels = b.groups(items, data, "forward")
        self.assertEqual(labels, {(1, "A", "B"): {(0, 2, 2)}})
        self.assertEqual(p.markable(items, labels), labels)
        self.assertEqual(
            b.masking(labels, items, data)["fixed_agreement_first_second"], [1, 1]
        )

    def test_multiple_questions_needed(self):
        items = [item(1, "A+C", "B+D"), item(1, "A+C", "B+C+E"), item(2, "C", "D")]
        labels = {
            (1, "A", "B"): {(0, 0, 0), (1, 0, 0)},
            (1, "C", "D"): {(0, 2, 2), (2, 0, 0)},
        }
        counts, filled = b.coverage(labels, items)
        self.assertEqual(filled, {0, 2})
        self.assertEqual(
            [counts[k] for k in ("complete_multiple", "complete_single", "length")],
            [1, 1, 1],
        )
        self.assertEqual(
            b.coverage({(1, "A", "B"): labels[1, "A", "B"]}, items)[1], set()
        )

    def test_sufficient_repeats_in_one_row(self):
        items = [item(1, "AAA", "BBB")]
        labels = b.groups(items, [a.analyse("AAA", "BBB")], "forced")
        self.assertTrue(b.qualify(labels, items))
        self.assertFalse(b.qualify(labels, items, 3))
        self.assertFalse(p.other_evidence(items, labels))

    def test_excluding_entire_row(self):
        items = [item(r, "A", "B") for r in (1, 1, 1, 2, 3)]
        key = (1, "A", "B")
        g = {key: {(k, 0, 0) for k in range(5)}}
        self.assertEqual(p.other_evidence(items, g), {key: {(3, 0, 0), (4, 0, 0)}})

    def test_shared_only_when_copresented(self):
        items = [item(r, "AC", "BD") for r in range(5)]
        g = {
            (1, "A", "B"): {(k, 0, 0) for k in range(5)},
            (1, "C", "D"): {(k, 1, 1) for k in range(5)},
        }
        self.assertEqual(p.omit_shared(items, g)["lost_questions"], 2)
        self.assertEqual(p.omit_shared(items, g, per=1)["lost_questions"], 0)
        self.assertEqual(p.omit_shared(items, g, per=1)["remaining_whole_formulas"], 5)

    def test_abstentions_dont_count_twice(self):
        items = [item(r, "AC", "BD") for r in range(5)]
        g = {
            (1, "A", "B"): {(k, 0, 0) for k in range(5)},
            (1, "C", "D"): {(k, 1, 1) for k in range(5)},
        }
        self.assertEqual(
            p.one_abstention(items, g)["complete_without_abstentions"], [3, 4]
        )


def question(n, j, site, holder="P", physical="P", token=3):
    return {
        "q": n,
        "judge": j,
        "page": holder,
        "collator": site,
        "rows": [
            {"page": physical, "line": 1, "tokens": [{"k": token, "places": [0]}]}
        ],
    }


class Packets(unittest.TestCase):
    def test_two_masks_same_judge(self):
        key = [question(1, 1, "A"), question(2, 1, "B"), question(3, 2, "C", "Q", "Q")]
        t = h.inspect_key(key)
        self.assertEqual(t["within_folder"]["visible_in_same_formula"], 2)
        self.assertEqual(t["single_swaps_removing_shared_rows"], 2)
        key[1]["judge"] = 2
        self.assertFalse(h.inspect_key(key)["within_folder"]["visible_on_same_row"])

    def test_physical_holder_and_repeated_masks(self):
        for q in [
            question(2, 1, "C", "Q"),
            question(2, 1, "A"),
            question(2, 1, "B", physical="Q"),
        ]:
            counts = h.inspect_key([question(1, 1, "A"), q])
            self.assertEqual(counts["within_folder"]["visible_on_same_row"], 0)
        key = [question(1, 1, "A"), question(2, 1, "C", token=4)]
        self.assertEqual(h.inspect_key(key)["within_folder"]["visible_on_same_row"], 2)
        self.assertEqual(
            h.inspect_key(key)["within_folder"]["visible_in_same_formula"], 0
        )

    def test_duplicates(self):
        q = question(1, 1, "A")
        with self.assertRaises(ValueError):
            h.inspect_key([q, q])
        q["rows"][0]["tokens"][0]["places"].append(0)
        with self.assertRaises(ValueError):
            h.inspect_key([q])

    def test_release(self):
        data = b.run()
        self.assertEqual(data["alignment"]["always_three"], 12)
        self.assertEqual(data["alignment"]["uncertain_threshold"], 0)
        self.assertEqual(data["questions"]["forward"]["coverage"]["complete"], 50)
        self.assertEqual(data["questions"]["forced"]["inventory"]["sites"], 82)

    def test_packet_projection(self):
        sims = p.run()
        self.assertEqual(sims["packet"]["coverage"]["complete"], 50)
        self.assertEqual(sims["other_evidence"]["coverage"]["complete"], 43)
        self.assertEqual(sims["omit_shared"]["remaining_whole_formulas"], 46)
        out = h.replay()
        self.assertEqual(out["question_rows"], sims["overlap"]["question_rows"])
        self.assertEqual(out["rendered"]["positions_both_boxed_and_visible"], 12)
        self.assertEqual(out["rendered"]["boxes"], 77)
        self.assertEqual(out["single_swaps_removing_shared_rows"], 16)


if __name__ == "__main__":
    unittest.main()
