"""The keyed test of the argument as arbiter on 1929/30 (scripts/arbiter2930.py): the parts that need no data."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "ms1927"))
import arbiter2930 as A


def test_the_uniform_typing_keeps_what_holds_two_formulas_apart():
    assert A.uniform("A \\rightarrow B") == ("$A\\to B$", False)
    assert A.uniform("$A \\to A = w \\quad f \\to A = w$") == ("$A\\to A=w\\quad f\\to A=w$", False)      # two formulas typed as one stay two
    assert A.uniform("$(A \\sim B) \\to (A \\to B)$")[0] == "$(A\\sim B)\\to(A\\to B)$"                   # "equivalent" is not typed as a negation sign
    assert A.uniform("$\\mathfrak{A} \\vee \\overline{\\mathfrak{B}}$")[0] == "$\\mathfrak A\\vee\\overline{\\mathfrak B}$"


def test_a_made_change_is_a_letter_for_a_letter_or_a_link_for_a_link():
    assert A.swap(("a",), ("u",)) and A.swap(("\\vee",), ("\\&",)) and A.swap(("\\mathfrak A",), ("B",)) and A.swap(("x", "y"), ("y", "x"))
    assert not A.swap((), ("\\to",)) and not A.swap(("\\to",), ())                # an arrow put in or left out: decided by the form
    assert not A.swap(("a",), ("\\to",)) and not A.swap(("(",), (")",)) and not A.swap(("\\vee",), ("\\o",))
    assert not A.swap(("a", "b", "c"), ("x", "y", "z"))


def test_the_score_counts_a_choice_against_what_the_ink_has():
    d = tempfile.mkdtemp(); os.makedirs(f"{d}/opus")
    places = [dict(id=1, page=10, row=2, mark=1, group="readers", A="$a$", B="$b$", transcription_is="A"),
              dict(id=2, page=10, row=3, mark=1, group="made", A="$a$", B="$b$", transcription_is="B"),
              dict(id=3, page=10, row=4, mark=1, group="made", A="$a$", B="$b$", transcription_is="A"),
              dict(id=4, page=10, row=5, mark=1, group="typing", A="$a$", B="$b$", transcription_is="A"),
              dict(id=5, page=10, row=6, mark=1, group="readers", A="$a$", B="$b$", transcription_is="B")]
    json.dump(dict(places=places), open(f"{d}/host-only.json", "w"))
    open(f"{d}/opus/answers.tsv", "w").write("1\tB\t90\t-\tx\n2\tB\t80\t-\tx\n3\tB\t70\t-\tx\n4\tA\t60\t-\tx\n5\teither\t50\t-\tx\n")
    R = {r["id"]: r for r in A.judge(d)}
    assert (R[1]["took"], R[1]["result"]) == ("reader", "right")                 # the readers' formula where the photograph has it
    assert (R[2]["took"], R[2]["result"]) == ("transcription", "right")          # the agreed formula of a made place
    assert (R[3]["took"], R[3]["result"]) == ("reader", "wrong")                 # the made change taken
    assert R[4]["result"] == "no truth" and R[5]["result"] == "no choice"
