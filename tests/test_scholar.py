"""The printing rule of the scholar stage (notebook H26b, H26c) and its application to a row's formulas."""
import os, sys, unittest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [f"{HERE}/scripts", f"{HERE}/scripts/ms1927", f"{HERE}/src"]
import scholar, gaps2930
import formula_check as FC

SY = lambda t: tuple(FC.symbols(t) or ()) if t else None
P = lambda same_as, first="$a \\to b$", second=None, third=None, page=7: dict(page=page, row=3, n=1, first=first, second=second, third=third, same_as=same_as)
A = lambda verdict, formula, cert=90: dict(verdict=verdict, formula=formula, cert=cert, note="")


class Rule(unittest.TestCase):
    def act(self, p, an, **k):
        return scholar.verdict_and_act(p, an, sy=SY, **k)[1]

    def test_absence_is_not_a_vote(self):
        p = P("none", second="$a \\to c$")
        with self.assertRaises(ValueError):
            self.act(p, A("change", ""))
        self.assertEqual(self.act(p, A("change", p["second"])), "print the scholar's formula with the doubt mark")

    def test_two_blind_readers_and_the_scholar(self):
        p = P("second", second="$a \\to c$", third="$a\\to c$")
        self.assertEqual(self.act(p, A("change", "$a \\to c$")), "print the scholar's formula, no mark")
        self.assertEqual(self.act(p, A("change", "$a \\to c$", 55)), "nothing")              # under the certainty: as keep
        self.assertEqual(self.act(p, A("change", "$a \\to d$")), "block G only")
        self.assertEqual(self.act(p, A("keep", "$a \\to b$")), "nothing")
        self.assertEqual(self.act(p, A("open", "$a \\to b$")), "note in block G")

    def test_one_blind_reader(self):
        p = P("neither", second="$a \\to c$", third="$a \\to d$")
        self.assertEqual(self.act(p, A("change", "$a \\to d$")), "print the scholar's formula with the doubt mark")
        self.assertEqual(self.act(p, A("change", "$a \\to c$")), "print the scholar's formula with the doubt mark")

    def test_never_against_two_readers_who_agree(self):
        for cls in ("collator", "never doubtful"):
            p = P(cls, second="$a \\to c$", third="$a \\to b$")
            self.assertEqual(self.act(p, A("change", "$a \\to c$")), "set the doubt mark, the scholar's formula to block G")
            self.assertEqual(self.act(p, A("change", "$x$")), "set the doubt mark, the scholar's formula to block G")

    def test_bar_of_an_inference_only_on_the_named_pages(self):
        p = P("never doubtful", first="$\\overline{+(S \\& P)}$", page=49)
        self.assertEqual(self.act(p, A("change", "$+(S \\& P)$"), bar_pages=(49,)), scholar.BAR_OFF)           # no mark was there, none is set
        self.assertEqual(self.act(p, A("keep", "$\\overline{+(S \\& P)}$"), bar_pages=(49,), line_noted=True), scholar.BAR_OFF)
        self.assertEqual(self.act(p, A("keep", "$\\overline{+(S \\& P)}$"), bar_pages=(49,)), "nothing")
        self.assertEqual(self.act(p, A("change", "$+(S \\& P)$")), "set the doubt mark, the scholar's formula to block G")
        self.assertEqual(self.act(p, A("change", "$+(S \\& \\overline{P})$"), bar_pages=(49,)), "set the doubt mark, the scholar's formula to block G")

    def test_bar_of_an_inference_and_the_doubt_mark(self):
        f = "$\\overline{+(S \\& P)}$"; an = A("change", "$+(S \\& P)$")
        same = P("neither", first=f, second=f, third="$+ (S \\& P)$", page=50)                # every reader has the same signs under the stroke
        self.assertEqual(self.act(same, an, bar_pages=(50,)), scholar.BAR_OFF)
        other = P("neither", first=f, second="$M \\to S$", third="$\\underline{M \\to S}$", page=50)   # the readers' formula at this mark is another one
        self.assertEqual(self.act(other, an, bar_pages=(50,)), scholar.BAR_NOTE)
        none = P("neither", first=f, second=None, third=None, page=50)
        self.assertEqual(self.act(none, an, bar_pages=(50,)), scholar.BAR_NOTE)

    def test_without_bar(self):
        self.assertEqual(scholar.without_bar("$\\overline{S \\to \\overline{P}}$"), "$S \\to \\overline{P}$")
        self.assertIsNone(scholar.without_bar("$\\overline{M} \\to \\overline{P}$"))          # two bars, none over the whole
        self.assertIsNone(scholar.without_bar("$\\overline{P}$"))                             # a barred letter is a negated letter
        self.assertIsNone(scholar.without_bar("$S \\to P$"))


class Apply(unittest.TestCase):
    def row(self):
        return [dict(text="wenn", struck=False, cert=None), dict(text="$a \\to b$", struck=False, cert=90), dict(text="$c$", struck=False, cert=90)]

    def place(self, act, answer="$a \\to c$", n=1, first="$a \\to b$"):
        return dict(n=n, first=first, verdict="changes", act=act, answer=answer, cert=90, note="seen")

    def test_printed_only_when_the_rule_says_print(self):
        t = self.row(); gaps2930.apply_scholar(t, [self.place("print the scholar's formula, no mark")], "p007", 3)
        self.assertEqual(t[1]["text"], "$a \\to c$"); self.assertFalse(gaps2930.formula_doubt(t[1])); self.assertEqual(t[1]["scholar"]["was"], "$a \\to b$")
        t = self.row(); gaps2930.apply_scholar(t, [self.place(scholar.BAR_OFF)], "p007", 3)
        self.assertEqual(t[1]["text"], "$a \\to b$"); self.assertFalse(gaps2930.formula_doubt(t[1]))
        t = self.row(); gaps2930.apply_scholar(t, [self.place("set the doubt mark, the scholar's formula to block G")], "p007", 3)
        self.assertEqual(t[1]["text"], "$a \\to b$"); self.assertTrue(gaps2930.formula_doubt(t[1]))
        t = self.row(); gaps2930.apply_scholar(t, [self.place("block G only")], "p007", 3)
        self.assertEqual(t[1]["text"], "$a \\to b$"); self.assertFalse(gaps2930.formula_doubt(t[1]))

    def test_a_formula_that_is_not_in_the_row_stops_the_run(self):
        with self.assertRaises(ValueError):
            gaps2930.apply_scholar(self.row(), [self.place("block G only", first="$z$")], "p007", 3)

    def test_second_identical_formula_when_first_answer_is_missing(self):
        row = self.row()
        row.insert(1, dict(row[1], struck=True))
        row[3]["text"] = row[2]["text"]
        second = self.place("print the scholar's formula with the doubt mark", n=2)
        gaps2930.apply_scholar(row, [second], "p007", 3)
        self.assertEqual([i for i,t in enumerate(row) if "scholar" in t], [3])
        self.assertEqual(row[2]["text"], second["first"])
        self.assertEqual(row[3]["text"], second["answer"])

    def test_every_subset_of_repeated_occurrences(self):
        from itertools import product
        checked = 0
        for length in range(1,6):
            for values in product(("$a$","$b$"),repeat=length):
                for mask in range(1 << length):
                    row = [dict(text=v, struck=False, cert=90) for v in values]
                    wanted = [i for i in range(length) if (mask >> i) & 1]
                    places = [self.place("print the scholar's formula, no mark", f"$c_{i}$", i+1, values[i])
                              for i in reversed(wanted)]
                    gaps2930.apply_scholar(row,places,"p007",3)
                    self.assertEqual([i for i,t in enumerate(row) if "scholar" in t], wanted)
                    self.assertEqual([t["text"] for t in row],
                                     [f"$c_{i}$" if i in wanted else v for i,v in enumerate(values)])
                    checked += 1
        self.assertEqual(checked,1364)

    def test_no_partial_edits_on_missing_duplicate_or_blank(self):
        action = "print the scholar's formula, no mark"
        first = self.place(action)
        for bad in (self.place(action, n=2, first="$z$"),
                    self.place(action, n=1, first="$c$"),
                    self.place(action, n=2, first="$c$", answer="")):
            row = self.row()
            with self.assertRaises(ValueError):
                gaps2930.apply_scholar(row, [first,bad], "p007", 3)
            self.assertEqual(row,self.row())


for _c in (Rule, Apply):                               # scripts/run_tests.py runs module-level test_* functions
    for _n in [m for m in dir(_c) if m.startswith("test_")]:
        globals()[f"test_{_c.__name__.lower()}_{_n[5:]}"] = (lambda c=_c, n=_n: c(n).debug())

if __name__ == "__main__":
    unittest.main()


def test_a_third_reading_goes_to_the_occurrence_it_was_made_at():
    import scholar as SC
    row = "$n$ ist die zahl der glieder und $m$ die der felder, so dass $n$ gilt"
    fs, used = SC.pair_third(row, [dict(text="$n$", token_index=12, second="$u$", third="$n$")])
    assert fs == ["$n$", "$m$", "$n$"] and list(used) == [2]
    fs, used = SC.pair_third(row, [dict(text="$n$", token_index=1, second="$u$", third="$n$")])
    assert list(used) == [0]
    # two entries of one spelling: each gets its own occurrence, in whatever order they are listed
    fs, used = SC.pair_third(row, [dict(text="$n$", token_index=12, second="a", third="b"), dict(text="$n$", token_index=0, second="c", third="d")])
    assert used[2]["second"] == "a" and used[0]["second"] == "c"
    # no position recorded: the first free occurrence, as before
    assert list(SC.pair_third(row, [dict(text="$n$", second="a", third="b")])[1]) == [0]
    # a formula with a stop after it is still one formula
    assert SC.pair_third("so gilt $a = b$. ferner $c$", [dict(text="$c$", token_index=4)])[0] == ["$a = b$", "$c$"]
