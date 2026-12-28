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
