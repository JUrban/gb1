"""Historical controls for collate.py at 2731a05d. A fix should change some outcomes."""

import unittest

import moves72 as m
import passages72 as p


class Edge(unittest.TestCase):
    def apply(self, op, source, text, *, first, stay):
        tokens = [
            {"row": r, "k": k, "text": w, "struck": False}
            for r, k, w in [
                (1, 1, "target"),
                (2, 1, "left"),
                (2, 2, source),
                (2, 3, "right"),
            ]
        ]
        move = {"row": 2, "op": "move", "where": "2", "text": "after r01:1", "cert": 85}
        change = {
            "row": 2,
            "op": op,
            "where": "after 2" if op == "insert" else "2",
            "text": text,
            "cert": 80,
        }
        ops = [change, move] if first else [move, change]
        out, skipped = m.C.apply(
            tokens, ops, rows={1, 2}, page="P", moves=("stay",) if stay else ()
        )
        self.assertFalse(skipped)
        return [t["text"] for t in out]

    def test_replacement_and_formula(self):
        for op, source, text, pieces in [
            ("replace", "a", "x y", ["x", "y"]),
            ("formula", "¤", "$x$!", ["$x$", "!"]),
            ("formula", "(¤)", "$x$", ["(", "$x$", ")"]),
        ]:
            for first in (False, True):
                for stay in (False, True):
                    with self.subTest(op=op, source=source, first=first, stay=stay):
                        expected = (
                            ["target", pieces[0], "left", *pieces[1:], "right"]
                            if first and stay
                            else ["target", *pieces, "left", "right"]
                        )
                        self.assertEqual(
                            self.apply(op, source, text, first=first, stay=stay),
                            expected,
                        )

    def test_genuine_insert(self):
        for first in (False, True):
            for stay in (False, True):
                self.assertEqual(
                    self.apply("insert", "a", "x y", first=first, stay=stay),
                    ["target", "a", "left", "x", "y", "right"]
                    if stay
                    else ["target", "a", "x", "y", "left", "right"],
                )


class Replay(unittest.TestCase):
    def test_release(self):
        summary = m.released()
        misses = {
            k for k, v in summary["cases"].items() if not v["old"] and v["changes"]
        }
        self.assertEqual(
            misses,
            {"n20_06/page029", "n79_07/page054", "n79_26/page091", "n79_28/page095"},
        )
        for k, v in {
            "pages": 92,
            "moves": 130,
            "skipped": 0,
            "skip_changed": 0,
            "extended": 16,
            "extended_missed": 0,
            "extended_unchanged_flag": 0,
        }.items():
            self.assertEqual(summary["totals"][k], v)
        self.assertTrue(
            all(not tally["content"] for tally in summary["changes"].values())
        )
        self.assertEqual(
            summary["changes"]["order+stay+source"],
            {"same": 76, "order": 14, "address": 2},
        )

    def test_layout_order(self):
        self.assertEqual(p.inversions(), {"101:r07": [7, 8, 9, 10, 11, 6]})
        base, ops = p.layout(101)
        self.assertFalse(m.inverted(base, ops, "other"))
        self.assertFalse(m.inverted(base, p.chain101(ops), "P"))

    def test_marked(self):
        cases = p.passages()
        self.assertFalse(cases[29]["stay"]["struck_phrase"])
        self.assertTrue(cases[29]["expand_later+stay"]["struck_phrase"])
        self.assertEqual(cases[54]["stay"]["change"], "same")
        self.assertTrue(cases[54]["stay"]["exclamation_attached"])
        self.assertEqual(cases[75]["order"]["failed_valuations_AB"], [[1, 1]])
        self.assertFalse(cases[75]["chain"]["failed_valuations_AB"])
        for n, keys in [
            (75, ["heading", "right_column", "both_laws"]),
            (101, ["boxed_note", "end_of_note", "main_line"]),
        ]:
            self.assertEqual(
                [k for k, v in cases[n].items() if all(v[w] for w in keys)], ["chain"]
            )
        for n, key in [(91, "same_as_struck"), (95, "right_block")]:
            self.assertFalse(cases[n]["default"][key])
            self.assertTrue(cases[n]["order"][key])

    def test_rehearsal(self):
        results = p.rehearsal()
        self.assertEqual(len(results), 8)
        self.assertEqual(
            {(s["n"], s["word_edits"]) for s in results.values()}, {(24, 10)}
        )
        self.assertEqual(results["default"]["exact"], 14)
        self.assertEqual(results["order+stay+source"]["exact"], 21)


if __name__ == "__main__":
    unittest.main()
