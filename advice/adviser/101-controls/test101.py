"""Check the selection, the reader display and the hidden scoring map."""

import csv
import itertools
import json
import re
import tempfile
import unittest
import unittest.mock
from pathlib import Path

import audit101 as audit
import match101 as m
import packet101 as pkt


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (m.H91 / "pages.md").read_text()
        cls.groups, cls.pool, cls.options, cls.pairs = m.plan(cls.text, m.kinds())

    def test_rows_and_placement(self):
        text = """## Page 3

(the end of page 2, for the context)

    l04: links und rechts

    l01: genau $x + y$ hier

(the beginning of page 4, for the context)

    l01: links und rechts
"""
        q, pool = m.collect(text)
        self.assertFalse(q)
        self.assertEqual(
            [(s.page, s.row, s.index, s.right) for s in pool],
            [(3, 1, i, 3 - i) for i in range(4)],
        )
        self.assertEqual(pool[1].types, ("word", "formula"))
        self.assertEqual(pool[2].types, ("formula", "word"))
        self.assertNotEqual(pool[1].shape, pool[2].shape)
        for line in (
            "x ⟦1⟧ [y?]",
            "x ⟦1⟧ $◌$",
            "x ⟦1⟧. y",
            "⟦1⟧ y",
            "x ⟦1⟧ y ⟦2⟧",
            "$a$ ⟦1⟧ $b$",
            "x ⟦1⟧ ~~y~~",
        ):
            self.assertFalse(m.site(1, 1, line, 1).usable)
        for i in range(4):
            line = "genau $x + y$ hier"
            self.assertEqual(pkt.remove(m.insert(line, i), 0), line)

    def test_exhaustive_page_choices(self):
        # At fixed page and margins a longer distance (then later address)
        # can never improve an optimum. Enumerate every remaining combination.
        menus = []
        for page in sorted(self.options):
            best = {}
            for p in self.options[page]:
                t, g = p.target, p.gap
                self.assertEqual((t.page, t.shape), (g.page, g.shape))
                self.assertNotEqual(t.row, g.row)
                key = (min(g.index, g.right) == 0, g.formulas != 0)
                cost = abs(t.index - g.index) + abs(t.right - g.right)
                choice = cost, (page, t.row, t.index, g.row, g.index)
                best[key] = min(best.get(key, choice), choice)
            menus.append([None, *best.items()])
        totals = []
        for selection in itertools.product(*menus):
            chosen = [x for x in selection if x]
            if len(chosen) != 8:
                continue
            e = sum(k[0] for k, _ in chosen)
            f = sum(k[1] for k, _ in chosen)
            totals.append(
                (
                    abs(e - 3) + abs(f - 3),
                    sum(v[0] for _, v in chosen),
                    tuple(v[1] for _, v in chosen),
                    e,
                    f,
                )
            )
        self.assertEqual(min(row[-1] for row in totals), 5)
        self.assertTrue(min(totals)[2] == tuple(p.address for p in self.pairs))
        self.assertTrue(
            m.choose({k: v[::-1] for k, v in self.options.items()}) == self.pairs
        )

    def test_context_and_main_text(self):
        def stripped(text, empty):
            # Compare the entire displays independently of the builder.
            out = []
            for line in text.splitlines(keepends=True):
                for n in empty:
                    s = f"⟦{n}⟧"
                    line = line.replace(s + " ", "").replace(" " + s, "")
                out.append(re.sub(r"⟦\d+⟧", "?", line))
            return "".join(out)

        revised, ids, _ = pkt.packet()
        old_empty = {s.number for s in self.groups["empty"]}
        new_empty = {n for n, i in ids.items() if i == 0}
        self.assertEqual(len(new_empty), 8)
        self.assertTrue(stripped(self.text, old_empty) == stripped(revised, new_empty))
        self.assertTrue(
            [i for i in ids.values() if i]
            == [i for i in range(1, 65) if i not in old_empty]
        )
        self.assertEqual(list(map(int, m.v.GAP.findall(revised))), list(range(1, 65)))

    def test_length_vote_ignores_page(self):
        def place(p, i):
            return m.site(p, 1, "x " * i + "⟦1⟧ y", 1)

        s = place(1, 2)
        self.assertEqual(audit.length_vote(s, [s, place(2, 4)], [place(3, 1)]), 0)
        self.assertEqual(audit.length_vote(s, [s, place(2, 3)], [place(3, 1)]), 0.5)

    def test_packet_and_scorer(self):
        with tempfile.TemporaryDirectory() as parent:
            d = Path(parent) / "reader"
            pkt.write(d)
            self.assertEqual(
                sorted(p.name for p in d.iterdir()), ["TASK.md", "pages.md"]
            )
            with self.assertRaises(FileExistsError):
                pkt.write(d)
            with self.assertRaises(ValueError):
                pkt.write(m.HERE)
            revised, ids, _ = pkt.packet()
            answers = d / "answers.tsv"
            # Simulate correct answers in memory. No key file is emitted.
            with (m.H91 / "places.tsv").open() as f:
                exact = {
                    int(row["number"]): "$" + row["key"].strip("$") + "$"
                    for row in csv.DictReader(f, delimiter="\t")
                    if row["kind"] == "formula taken out"
                }
            with unittest.mock.patch.object(
                audit,
                "read_new",
                return_value={
                    n: audit.a.ma.kind_of(
                        exact.get(i, "not determined") if i else "nothing"
                    )
                    for n, i in ids.items()
                },
            ):
                result = audit.score_reader(d)
            self.assertEqual(result["both_correct"], 8)
            self.assertEqual(result["all_formula"], {"correct": 28})
            self.assertEqual(result["real_responses"], {"not determined": 28})
            rows = [f"{n}\tnothing\t90\ttest\n" for n in ids]
            answers.write_text("".join(rows))
            result = audit.score_reader(d)
            self.assertEqual(result["both_correct"], 0)
            self.assertEqual(result["new_empty"], {"correct": 8})
            self.assertEqual(result["paired_formula"], {"false_empty": 8})
            for bad in (
                rows[:-1],
                rows[:1] + rows[:-1],
                [rows[0].replace("90", "101")] + rows[1:],
            ):
                answers.write_text("".join(bad))
                with self.assertRaises(ValueError):
                    audit.read_new(d, revised, 64)
            answers.write_text("".join(rows))
            (d / "pages.md").write_text(self.text)
            with self.assertRaises(ValueError):
                audit.read_new(d, revised, 64)

    def test_totals(self):
        self.assertEqual(
            audit.audit(), json.loads((m.HERE / "counts.json").read_text())
        )


if __name__ == "__main__":
    unittest.main()
