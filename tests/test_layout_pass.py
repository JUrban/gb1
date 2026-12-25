"""The layout step moves and removes words and changes none (scripts/layout_pass.py)."""
import importlib.util, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
spec = importlib.util.spec_from_file_location("layout_pass", f"{ROOT}/scripts/layout_pass.py")
lp = importlib.util.module_from_spec(spec); spec.loader.exec_module(lp)

LINES = [dict(line=0, lm_text="titel"),
         dict(line=1, lm_text="a b c d e"),
         dict(line=2, lm_text="x y z", corrected=dict(text="x y")),
         dict(line=3, lm_text="weg damit ganz"),
         dict(line=4, lm_text="und weiter"),
         dict(line=5, lm_text="p q")]
ANS = [dict(row=3, struck="all", sure="sure"),
       dict(row=1, struck=[2, 9], sure="probable"),
       dict(row=2, role="insertion", target=dict(row=1, after_word=3), continues=[5], sure="sure"),
       dict(row=4, struck="all", sure="unsure"),
       dict(row=0, role="heading", sure="sure")]


def texts(struck, moves):
    used = [e for e in ANS if lp.used(e)]
    return lp.present(LINES, used, struck, moves)


def test_layers_moves_only():
    t = texts(False, True)
    assert t == {0: "titel", 1: "a b c x y p q d e", 2: "", 3: "weg damit ganz", 4: "und weiter", 5: ""}


def test_nostruck_removes_only():
    t = texts(True, False)
    assert t == {0: "titel", 1: "a c d e", 2: "x y", 3: "", 4: "und weiter", 5: "p q"}


def test_survive_does_both_and_keeps_every_other_word():
    t = texts(True, True)
    assert t == {0: "titel", 1: "a c x y p q d e", 2: "", 3: "", 4: "und weiter", 5: ""}
    before = sorted(w for l in LINES for w in lp.row_text(l).split())
    after = sorted(w for v in texts(False, True).values() for w in v.split())
    assert before == after                                  # moving loses and invents nothing


def test_insertion_into_an_insertion_stays():
    ans = [dict(row=2, role="insertion", target=dict(row=5, after_word=0), sure="sure"),
           dict(row=5, role="insertion", target=dict(row=1, after_word=0), sure="sure")]
    t = lp.present(LINES, ans, False, True)
    assert t[1] == "p q a b c d e" and t[2] == "x y" and t[5] == ""
