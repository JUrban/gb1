"""The script of one capital letter, asked without any typing shown to the reader (scripts/ms1927/script_groups.py)."""
import os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src", HERE]
import script_groups as SG  # noqa: E402

W = lambda text, row, k, **kw: dict(dict(text=text, struck=False, row=row, k=k, pg="P"), **kw)
F = lambda text, row, k, second=None, cert=90, **kw: W(text, row, k, cert=cert, second=dict(text=second, same=False) if second else dict(text=text, same=True), **kw)


def lists():
    T = [F("$\\mathfrak{Sol}(A)\\to B$", 1, 1, second="$Sol(A)\\to B$"), W("also", 1, 2), F("$\\mathfrak{Sol}(B)\\to C$", 2, 1, second="$Sol(B)\\to C$"),
         F("$Sol(A)\\to A$", 3, 1), F("$Sol(a)\\to Sol(b)$", 4, 1), F("$\\mathfrak S\\to \\mathfrak T$", 5, 1), F("$\\mathfrak T\\to \\mathfrak S$", 6, 1),
         F("$S(a)\\to b$", 7, 1), F("$a\\to S$", 8, 1), F("$\\mathfrak S\\to S$", 9, 1), F("$A\\to B$", 10, 1, second="$A\\to C$")]
    return {"P": dict(page=40, run="R", tokens=T)}


def test_the_name_in_dispute_and_what_the_notebook_offers():
    L = lists(); D = SG.names_in_dispute(L)
    assert len(D) == 1 and sorted(next(iter(D.values()))) == [("P", 0), ("P", 2)]                         # one name, on two formulas; the dispute about a sign is another matter
    name = next(iter(D)); assert len(name[0]) == 3 and SG.german(name[0][0]) and not SG.german(name[1][0])
    P = SG.pool(L, name, framed=lambda n, i: True)
    assert P["asked"] == [("P", 0), ("P", 2)]
    assert P["latin name"] == [("P", 3)]                                                                  # the name once; the formula that has it twice is left out
    assert P["german single"] == [("P", 5)]                                                               # the capital once and as the first sign
    assert P["latin single"] == [("P", 7)]                                                                # not where it stands later in the formula, nor beside the other script


def test_the_gate_and_the_rule():
    items = [dict(id=k, kind="asked") for k in range(1, 7)] + [dict(id=7, kind="latin name", truth="latin"), dict(id=8, kind="latin single", truth="latin"),
             dict(id=9, kind="german single", truth="german"), dict(id=10, kind="repeat", of=1)]
    A = lambda a, c=90, g="g1": dict(answer=a, certainty=c, group=g, note="")
    ans = {k: A("latin") for k in range(1, 7)}; ans.update({7: A("latin"), 8: A("latin"), 9: A("german", g="g2"), 10: A("latin")})
    gate = {"latin name": 1, "latin single": 1, "german single": 1}
    S = SG.judge(items, ans, gate); assert S["gate_met"] and S["asked"]["latin"] == 6 and S["repeats"] == [1, 1] and S["groups"] == 2 and S["groups_holding_both_known_scripts"] == 0
    assert SG.decide(S)[0] == "latin"
    ans[2] = A("german", 85); S = SG.judge(items, ans, gate); assert SG.decide(S)[0] == "open"            # one the other way with certainty 80 or more: open
    ans[2] = A("german", 60); S = SG.judge(items, ans, gate); assert SG.decide(S)[0] == "latin"           # five of six and the sixth unsure
    ans[10] = A("german"); S = SG.judge(items, ans, gate); assert not S["gate_met"] and SG.decide(S)[0] == "nothing follows"      # a repeat answered otherwise
    ans[10] = A("latin"); ans[9] = A("latin"); S = SG.judge(items, ans, gate); assert not S["gate_met"]   # the known German capital called Latin
    ans[9] = A("german", g="g2"); ans.update({k: A("german", 90, "g2") for k in range(1, 7)}); ans[10] = A("german", g="g2")
    assert SG.decide(SG.judge(items, ans, gate))[0] == "german"


def test_answer_lines_with_or_without_the_word_item(tmp=None):
    import tempfile
    d = tempfile.mkdtemp(); f = os.path.join(d, "answers.tsv")
    open(f, "w", encoding="utf-8").write("item\tanswer\tcertainty\tgroup\tnote\nitem01\tLatin\t90\tg1\tround top\n7\tgerman\t72\tg2\thook\nitem 12\tcannot tell\t30\tg3\t-\n")
    A = SG.read_answers(f)
    assert sorted(A) == [1, 7, 12] and A[1]["answer"] == "latin" and A[7]["certainty"] == 72 and A[12]["group"] == "g3"      # the header line is no answer

