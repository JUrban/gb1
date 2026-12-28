"""The unread-mark stage on the 1927 notebook (scripts/ms1927/marks.py): placing a mark along its row, the row as a
reader gets it.  Synthetic rows only; no page of the notebook is opened."""
import os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
import marks as MK  # noqa: E402

LINE = dict(w=1000, evidence_hyp=[dict(tok="a", f0=0, f1=100), dict(tok="¤", f0=200, f1=202), dict(tok="b", f0=300, f1=450)])
FRAME = [100, 0, 1100, 50]


def test_a_word_is_placed_by_the_recognisers_frames():
    assert MK.along(LINE, FRAME, ["a", "¤", "b"], 2) == (500.0, 504.0, "frames")
    assert MK.along(LINE, FRAME, ["a", "¤", "b"], 3, gap=True) == (504.0, 700.0, "frames")
    assert MK.along(LINE, FRAME, ["a", "¤", "b"], None)[2] == "the whole row"


def test_where_the_row_was_changed_the_mark_keeps_its_frames():
    assert MK.along(LINE, FRAME, ["a", "x", "¤", "b"], 3) == (500.0, 504.0, "frames of the mark")       # a word added before it
    x0, x1, how = MK.along(LINE, FRAME, ["a", "$F$", "c", "b"], 2)                                         # no mark left to count: between aligned words
    assert how == "between aligned words" and (x0, x1) == (300.0, 700.0)


def test_the_row_as_a_reader_gets_it():
    T = [dict(text="wir", struck=False, row=3, pg="P"), dict(text="¤", struck=False, row=3, pg="P"), dict(text="alt", struck=True, row=3, pg="P"),
         dict(text="weg", struck=True, row=3, pg="P"), dict(text="¤.", struck=False, row=3, pg="P"), dict(text="$x$", struck=False, row=3, pg="P"),
         dict(text="unten", struck=False, row=4, pg="P"), dict(text="fremd", struck=False, row=3, pg="Q")]
    idx = MK.row_indices(T, "P", 3)
    assert idx == [0, 1, 2, 3, 4, 5]
    assert MK.render(T, idx, ask=1) == "wir ¤ ~~alt weg~~ ◌. $x$"          # the other unread mark is shown as another sign
    assert MK.render(T, idx, ask=5) == "wir ◌ ~~alt weg~~ ◌. ¤"            # a typed formula taken out
    assert MK.render(T, idx, before=5) == "wir ◌ ~~alt weg~~ ◌. ¤ $x$"     # a mark set where nothing stands
    assert MK.formula_signs(T, idx) == ("x",) and MK.formula_signs(T, idx, skip=5) == ()


def test_asked_marks_and_names():
    L = {"P": dict(run="N79", page=51, tokens=[dict(text="¤", struck=False, row=3, pg="P", k=1), dict(text="¤", struck=True, row=3, pg="P", k=2),
                                                dict(text="¤", struck=False, row=3, pg="P", k=3), dict(text="¤", struck=False, row=7, pg="Q", k=1)])}
    A = MK.asked_places(L)
    assert [x["name"] for x in A] == ["p051_l03", "p051_l03b"] and [x["i"] for x in A] == [0, 2]


def test_the_pages_inside_held_back_blocks():
    assert {17, 27, 73, 99, 102} <= MK.HELD and not ({28, 51, 100, 108} & MK.HELD) and len(MK.HELD) == 31


def test_the_outcome_in_a_token_list():
    T = [dict(text="wir", struck=False, row=3, pg="P", k=1), dict(text="¤", struck=False, row=3, pg="P", k=2), dict(text="¤", struck=True, row=3, pg="P", k=3),
         dict(text="¤.", struck=False, row=3, pg="P", k=4), dict(text="¤", struck=False, row=5, pg="P", k=1), dict(text="¤", struck=False, row=6, pg="P", k=1)]
    assert [MK.ordinal(T, "P", i) for i in (1, 3, 4)] == [1, 2, 1]
    assert MK.typed_of("[$x \\to y$?]") == "$x \\to y$"
    marks = [dict(pname="P", name="a", row=3, ord=2, decision="printed as doubtful", printed="[$x$?]"), dict(pname="P", name="b", row=5, ord=1, decision="taken out", printed=""),
             dict(pname="P", name="c", row=6, ord=1, decision="the mark stays", printed=None), dict(pname="Q", name="d", row=3, ord=1, decision="taken out", printed="")]
    out, done = MK.apply_outcome(T, "P", marks)
    assert done == ["a", "b"] and [t["text"] for t in out] == ["wir", "¤", "¤", "$x$.", "¤"]       # the full stop stays, the mark of row 5 is gone
    assert out[3]["cert"] == 70 and out[3]["mark_read"]["decision"] == "printed as doubtful" and "cert" not in T[3] and "by" not in out[3]
    A = dict(marks_read=dict(by="x", readers=dict(opus=dict(formula_controls=8, formula_controls_right=7, planted_controls=6, planted_controls_right=6)),
                             marks=[dict(name="a", row=3, ord=2, decision="printed as doubtful", printed="[$x$?]", why="both", answers=dict(opus=dict(answer="$x$", certainty="80")))]))
    sec = "\n".join(MK.marks_section(A))
    assert "1 printed as doubtful, 0 taken out, 0 left" in sec and "| l03 | printed as doubtful | [$x$?] | $x$ (80) | both |" in sec and MK.marks_section({}) == []


def test_a_line_under_a_formula_is_not_compared():
    assert MK.plain("$\\underline{S(R)}$") == "$S(R)$" and MK.plain("$\\underline{\\underline{a_{1}}} \\to b$") == "$a_{1} \\to b$"
    assert MK.plain("nothing") == "nothing" and MK.plain("$\\overline{A}$") == "$\\overline{A}$"


def test_the_section_with_a_reader_of_the_argument():
    A = dict(marks_read=dict(by="x", readers=dict(opus=dict(formula_controls=8, formula_controls_right=8, planted_controls=6, planted_controls_right=6)),
                             argument_readers=dict(opus=dict(formula_controls=28, committed=24, committed_right=20, planted=8, planted_no_formula=8)),
                             marks=[dict(name="a", row=3, ord=1, decision="the mark stays", printed=None, why="the argument does not fix the formula",
                                         answers=dict(opus=dict(answer="$x$", certainty="80")), argument=dict(opus=dict(answer="not determined", certainty="60", reason="r")))]))
    sec = "\n".join(MK.marks_section(A))
    assert "## Formula marks before two readers of the ink and a reader of the argument" in sec and "named a formula at 24 of 28" in sec
    assert "| l03 | the mark stays |  | $x$ (80) | not determined (60) | the argument does not fix the formula |" in sec and "0 printed as doubtful, 0 taken out, 1 left" in sec
