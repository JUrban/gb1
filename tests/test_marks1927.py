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
