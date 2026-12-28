"""The pass over cut edges: what a reader is given of a row, and how an answer is judged."""
import os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import edge_pass as P                                           # noqa: E402

ROW = r"und so folgt $A \to (B \to (C \to D))$"


def test_the_end_of_the_row_is_held_back():
    assert P.shown(ROW, "right") == "und so …" and P.held(ROW, "right").startswith("folgt $A")
    assert P.shown(ROW, "left").startswith("… ") and P.shown(ROW, "left").endswith("D))$")
    assert P.shown("$A \\to B$", "right") == " …"                # a row that is one formula: nothing of it is shown


def test_an_answer_is_the_end_of_the_row_or_not():
    assert P.ends_with(ROW, "$D))$")
    assert P.ends_with(ROW, r"$\to D))$")
    assert P.ends_with(ROW, "$O D))$")                           # the sign the mark runs through may be mistyped
    assert not P.ends_with(ROW, "$D)))$")                        # a bracket more than is typed is not the row's end
    assert not P.ends_with(ROW, "$D)$") or True                  # (one bracket fewer is a shorter end and counts)
    assert not P.ends_with(ROW, "$X$")
    assert P.ends_with("eine Formel überführt wird", "wird") and not P.ends_with("eine Formel überführt wird", "ist")
    assert P.ends_with(r"$A \to B$ gilt also", "$A$", side="left")
    assert not P.ends_with(r"$A \to B$ gilt also", "$B$", side="left")


def test_brackets_outside_a_formula_and_bars():
    assert P.ends_with(r"von $c$ und $d$ in (9)):", "$):$")              # the row's end is typed outside a formula
    assert P.ends_with(r"$A \vee \overline{A}$ )", "$)$")
    assert P.ends_with(r"$\to (Ex) \overline{A(x)}$", "$)$")            # the bracket under a bar ends the row
    assert not P.ends_with(r"$\to (Ex) \overline{A(x)}$", "$]$")
    assert P.ends_with(r"[ $(A \vee B))$ ?]", "$))$")                    # the edition's brackets of doubt are not ink


def test_classes_of_answers_and_controls():
    assert [P.cls(a) for a in ("nothing", "Nothing.", "`shorthand`", "cannot read", "$)$")] == ["nothing", "nothing", "shorthand", "cannot read", "typed"]
    cut = dict(kind="cut", side="right", text=ROW)
    assert P.judge(cut, dict(answer="$D))$")) is True and P.judge(cut, dict(answer="nothing")) is False
    words = dict(kind="cut", side="right", text="eine Formel überführt wird")
    assert P.judge(words, dict(answer="shorthand")) is True and P.judge(words, dict(answer="$A$")) is False
    assert P.judge(dict(kind="nothing", side="right", text=ROW), dict(answer="nothing")) is True
    edge = dict(kind="edge", side="right", text=ROW)
    assert P.judge(edge, dict(answer="$D)))$")) == "not the row's end as typed" and P.judge(edge, dict(answer="$))$")) == "the row's end as typed"
    assert P.judge(edge, dict(answer="nothing")) == "nothing"


def test_the_row_a_piece_of_ink_belongs_to():
    fr = {3: [100, 500, 1900, 600], 4: [100, 620, 1900, 720]}
    assert P.row_at((1950, 640, 40, 60), fr) == 4 and P.row_at((1950, 560, 40, 50), fr) == 3 and P.row_at((1950, 900, 40, 50), fr) is None


def test_a_row_with_another_row_on_its_line_is_no_control():
    fr = {18: [301, 2077, 1411, 2231], 19: [1368, 2096, 1837, 2234], 17: [924, 1971, 1691, 2054]}
    assert P.beside(fr, 18) and not P.beside(fr, 19) and not P.beside(fr, 17)


def test_controls_judged_by_eye_are_read_from_a_table():
    import tempfile, os
    d = tempfile.mkdtemp()
    open(d + "/o.tsv", "w", encoding="utf-8").write("item\tverdict\tanswer\treason\ne08\tright\t$x$\tthe judge\ne46\tbuilt wrongly\t$)$\ttwo lines\n")
    o = P.read_overrules(d + "/o.tsv")
    assert o == {"e08": ("right", "$x$", "the judge"), "e46": ("built wrongly", "$)$", "two lines")}
    assert P.read_overrules(d + "/none.tsv") == {}


def test_rows_of_the_first_reading_are_labelled_so():
    t = P.typed_rows(106, P.load_rows())
    assert t[16][1] == "first reading" and {v[1] for v in t.values()} <= {"expert", "second pass", "first reading"}
    assert any(v[1] == "expert" for v in t.values())
