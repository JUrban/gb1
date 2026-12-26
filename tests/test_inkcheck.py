"""The blind check of an ink prediction (scripts/inkcheck.py): how a row is cut, when two spans name the same
outline, and how a judge's lines are scored."""
import os, sys
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [os.path.join(HERE, "scripts")]
import inkcheck as K

TASK = dict(kind="test", rows={"A": dict(partners=[[1420, 1590]], rivals=[]), "B": dict(partners=[], rivals=[[1335, 1555]]), "C": dict(partners=[], rivals=[])})


def test_pieces_cover_the_row_and_overlap():
    assert K.pieces(600) == [0]
    for w in (781, 1362, 1940, 2400):
        c = K.pieces(w)
        assert c[0] == 0 and c[-1] + K.PIECE == w and all(b - a <= K.PIECE - K.LAP for a, b in zip(c, c[1:]))


def test_spans_hit_when_they_overlap_by_half_of_the_shorter():
    assert K.hits((377, 590), (435, 495)) and K.hits((440, 470), (435, 495)) and not K.hits((300, 440), (435, 495))
    assert not K.hits(None, (1, 2)) and K.span_of("B 1040-1180") == (1040, 1180) and K.span_of("none") is None


def test_best_answer_of_a_judge():
    assert K.judge_find(TASK, ["t01", "A 1430-1580", "same beginning", "80", "no"], [])[0] == "right"
    assert K.judge_find(TASK, ["t01", "B 1340-1550", "same beginning", "70", "no"], [])[0] == "rival"
    assert K.judge_find(TASK, ["t01", "none", "none", "60", "no"], [])[0] == "none named"
    assert K.judge_find(TASK, ["t01", "C 100-200", "same sign", "60", "no"], [])[0] == "another outline"
    assert K.judge_find(TASK, None, [])[0] == "none named"
    neg = dict(TASK, kind="negative")
    assert K.judge_find(neg, ["t01", "none", "none", "60", "no"], [])[0] == "right" and K.judge_find(neg, ["t01", "A 1-9", "same sign", "60", "no"], [])[0].startswith("wrong")
    v, listed = K.judge_find(TASK, ["t01", "A 1430-1580", "", "", ""], [["t01", "A", "1430-1580", "", "", ""], ["t01", "B", "1340-1550", "", "", ""], ["t01", "C", "none", "", "", ""]])
    assert listed == {"partner": 1, "rival": 1}


def test_signs_of_a_row():
    row = dict(expect=[dict(sign="A", span=[295, 355]), dict(sign="b", span=[575, 615])], absent=["A"])
    L = lambda sign, span: ["s01", sign, span, "a shorthand outline", "90"]
    assert K.judge_signs(row, [L("A", "300-350"), L("b", "570-610")]) == (2, 2, 0)
    assert K.judge_signs(row, [L("A", "300-350"), L("`A`", "860-900")]) == (1, 2, 1)
    assert K.judge_signs(dict(expect=[], absent=["A"]), [["s02", "none", "", "", ""]]) == (0, 0, 0)
    assert K.sign_of("$a_0$") == "a" and K.sign_of("`(`") == "("
