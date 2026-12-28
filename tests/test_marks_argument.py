"""The reader of the argument at the unread formula marks of the 1927 notebook (scripts/ms1927/marks_argument.py)."""
import os, random, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src", HERE]
import marks_argument as MA  # noqa: E402

W = lambda text, row, k, **kw: dict(dict(text=text, struck=False, row=row, k=k, pg="P"), **kw)


def test_a_row_with_numbered_places():
    T = [W("die", 1, 1), W("menge", 1, 2), W("$M$", 1, 3, cert=90, second=dict(same=True)), W("¤.", 1, 4), W("¤", 1, 5, struck=True), W("zahl", 1, 6, cert=60),
         W("$a$", 1, 7, cert=70), W("?", 1, 8, cert=50)]
    idx = list(range(len(T)))
    assert MA.row_text(T, idx) == "die menge $M$ ◌. ~~◌~~ [zahl?] [$a$ ?] ⟨…⟩"
    assert MA.row_text(T, idx, at={2: 4, 3: 5}, before={1: 6}) == "die ⟦6⟧ menge ⟦4⟧ ⟦5⟧. ~~◌~~ [zahl?] [$a$ ?] ⟨…⟩"
    assert MA.page_rows(T + [W("x", 2, 1, pg="Q")], "P") == {1: idx}


def test_kinds_of_answers():
    assert MA.kind_of("not determined")[0] == "not determined" and MA.kind_of("Not determined (x or y)")[0] == "not determined"
    assert MA.kind_of("nothing")[0] == "nothing" and MA.kind_of("")[0] == "not determined"
    k, v = MA.kind_of("$\\underline{M}$")
    assert k == "formula" and v == MA.kind_of("$M$")[1]


def test_the_two_halves_must_agree():
    blind = lambda a, b: dict(opus=dict(answer=a, certainty="80"), sonnet=dict(answer=b, certainty="70"))
    arg = lambda a: dict(opus=dict(answer=a, certainty="80", reason=""))
    row = dict(blind="printed as doubtful", same_place=True, answers=blind("$M$", "$M$"), argument=arg("$M$"))
    assert MA.decide(row, ["opus"])[:2] == ("printed as doubtful", "[$M$?]")
    assert MA.decide(dict(row, argument=arg("$N$")), ["opus"])[0] == "the mark stays" and "another formula" in MA.decide(dict(row, argument=arg("$N$")), ["opus"])[2]
    assert "does not fix" in MA.decide(dict(row, argument=arg("not determined")), ["opus"])[2]
    assert "misses nothing" in MA.decide(dict(row, argument=arg("nothing")), ["opus"])[2] and MA.decide(dict(row, argument=arg("nothing")), ["opus"])[0] == "the mark stays"
    assert MA.decide(row, [])[0] == "the mark stays"                      # no reader of the argument counts
    out = dict(blind="taken out", same_place=True, answers=blind("nothing", "nothing"))
    assert MA.decide(dict(out, argument=arg("nothing")), ["opus"])[0] == "taken out"
    assert MA.decide(dict(out, argument=arg("$x$")), ["opus"])[0] == "the mark stays"
    two = dict(blind="the mark stays", same_place=True, answers=blind("$M$", "$N$"), argument=arg("$N$"))
    assert MA.decide(two, ["opus"])[0] == "the mark stays" and "candidate" in MA.decide(two, ["opus"])[2]
    assert "candidate" not in MA.decide(dict(two, same_place=False), ["opus"])[2]


def test_controls_keep_away_from_asked_rows():
    T = []
    for r in range(1, 9):
        T += [W(w, r, k) for k, w in enumerate("wir setzen nun die zahl gleich".split(), 1)]
        T.append(W("$a$", r, 7, cert=90, second=dict(same=True)) if r % 2 else W("eins", r, 7))
    lists = dict(P=dict(page=40, tokens=T))
    C = MA.controls(lists, ["P"], 2, 8, random.Random(1), taken={("P", 1)})
    F = [c for c in C if not c.get("planted")]; G = [c for c in C if c.get("planted")]
    assert len(F) == 2 and all(c["row"] in (3, 5, 7) and c["key"] == "$a$" for c in F) and abs(F[0]["row"] - F[1]["row"]) > 1
    assert len(G) <= 1 and all(c["row"] % 2 == 0 and c["key"] == "nothing" for c in G)


def test_answers_file(tmp=None):
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/a.tsv", "w", encoding="utf-8").write("1\t$x$\t80\tthe letter of row 3\n⟦2⟧\tnot determined\t\n\nx\ty\n")
        A = MA.read_answers(f"{d}/a.tsv")
    assert A == {1: ("$x$", "80", "the letter of row 3"), 2: ("not determined", "", "")}
