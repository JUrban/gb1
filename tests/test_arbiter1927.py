"""Two typed formulas at one place and the argument as arbiter (scripts/ms1927/arbiter.py)."""
import os, random, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src", HERE]
import arbiter as AR  # noqa: E402

W = lambda text, row, k, **kw: dict(dict(text=text, struck=False, row=row, k=k, pg="P"), **kw)
F = lambda text, row, k, second=None, cert=90, **kw: W(text, row, k, cert=cert, second=dict(text=second, same=False) if second else dict(text=text, same=True), **kw)


def test_one_typing_for_every_candidate():
    assert AR.signs("$ (x)\\, F( x ) \\rightarrow\\mathfrak{A} $") == ["(", "x", ")", "F", "(", "x", ")", "\\to", "\\mathfrak A"]        # a German letter is one sign
    assert AR.show(AR.signs("$\\mathfrak{A}b \\to \\mathfrak{ab}$")) == "$\\mathfrak Ab\\to\\mathfrak{ab}$"
    assert AR.show(AR.signs("$\\bar{A} \\lor  B$")) == "$\\overline A\\vee B$" == AR.show(AR.signs("$\\overline A\\vee B$"))
    assert AR.show(AR.signs("$R(x,y)$")) == "$R(x, y)$" and AR.show(AR.signs("$\\overline{A \\& B}$")) == "$\\overline{A\\&B}$"
    for f in ("$(x) (Ey) R(x, y)$", "$\\overline{\\mathfrak{A}} \\& \\mathfrak B$", "$a_{n+1} = a_n + 1$", "$P(x)\\, \\to\\ Q$", "$a = b \\\\ b = c$",
              "$a \\\\ \\overline{b}$", "$\\left( a \\ne b \\right) \\Rightarrow \\varphi(1, 2)$", "$\\{a, b\\} \\le \\frak{M}$"):
        assert AR.norm(AR.show(AR.signs(f))) == AR.norm(f)                # the scorer sees the same formula
        assert AR.signs(AR.show(AR.signs(f))) == AR.signs(f)              # and typing it out again changes nothing


def test_what_two_readings_did_to_each_other():
    a, b = AR.signs("$P(x) \\to Q(y)$"), AR.signs("$P(y) \\to Q$")
    D = AR.differences(a, b)
    assert ("(", ("x",), ("y",)) in D and ("Q", ("(", "y", ")"), ()) in D
    near, ends = AR.pools([(a, b), (AR.signs("$F$"), AR.signs("$F(a)$"))])
    assert ("(", ("x",), ("y",)) in near and ("(", ("y",), ("x",)) in near and ("Q", (), ("(", "y", ")")) in near
    assert ends == [("right", ("(", "a", ")"))]


def test_a_wrong_formula_made_from_a_real_change():
    rng = random.Random(3); truth = AR.signs("$(x) (P(x) \\to Q(x))$")
    near, ends = AR.pools([(AR.signs("$R(x)$"), AR.signs("$R(y)$")), (AR.signs("$F$"), AR.signs("$F(a)$"))])
    for _ in range(20):
        d = AR.near_decoy(truth, near, rng)
        assert d is not None and AR.sound(d, truth) and abs(len(d) - len(truth)) <= 3
        e = AR.ends_decoy(truth, ends, rng)
        assert e is not None and AR.sound(e, truth) and (e[:len(truth)] == truth or len(e) < len(truth))
    assert AR.near_decoy(AR.signs("$a + b$"), near, rng) is None            # no real change fits: no decoy is invented
    assert not AR.sound(AR.signs("$P(x$"), AR.signs("$P(x)$")) and not AR.sound(AR.signs("$P(x)$"), AR.signs("$P( x )$"))
    assert not AR.sound(AR.signs("$\\overline{A$"), AR.signs("$\\overline{A}$")) and AR.sound(AR.signs("$P(y)$"), AR.signs("$P(x)$"))
    # the fault of the controls of H92: a command without its letter is no formula
    A = AR.signs("$\\overline{A}$")
    assert not AR.sound(A + ["\\mathfrak"], A) and not AR.sound(["\\mathfrak"] + AR.signs("$\\delta$"), AR.signs("$\\delta$")) and not AR.sound(A + ["\\overline"], A)
    script, _ = AR.pools([(AR.signs("$\\mathfrak{A} \\to B$"), AR.signs("$A \\to B$"))])
    assert set(script) == {(None, ("\\mathfrak A",), ("A",)), (None, ("A",), ("\\mathfrak A",))}
    for _ in range(20):
        d = AR.near_decoy(AR.signs("$A \\vee \\overline{A}0$"), script, rng)
        assert d is not None and "\\mathfrak" not in d and "\\mathfrak A" in d                         # the letter changes its script as a whole
    o = AR.other_decoy(AR.signs("$P(x)$"), [AR.signs("$P(x)$"), AR.signs("$Q(y)$"), AR.signs("$(x)(Ey)(z)R(x,y,z) \\to S(x,y,z)$")], rng)
    assert o == AR.signs("$Q(y)$")


def page(rows=12):
    T = []
    for r in range(1, rows + 1):
        T += [W(w, r, k) for k, w in enumerate("also gilt nun die formel".split(), 1)]
        if r == 2:
            T.append(F("$P(x) \\to Q(x)$", r, 6, second="$P(y) \\to Q(x)$"))
        elif r == 3:
            T.append(F("$x$", r, 6, second="$y$"))
        elif r == 4:
            T.append(F("$R(a)$", r, 6, second="$R(b)$", third=dict(settles=True, looks=[])))
        else:
            T.append(F(f"$P(x) \\to S_{r}(x)$", r, 6))
    return T


def test_places_and_controls():
    lists = dict(P=dict(page=40, run="N79", tokens=page()))
    asked = AR.asked_places(lists)
    assert [(x["row"], x["sub"], x["ord"]) for x in asked] == [(2, "long", 1), (3, "short", 1)]         # the settled pair is not asked
    ctl, unmet, pool = AR.control_places(lists, ["P"], asked, dict(near=1, ends=1, other=1, neither=1, third=1), random.Random(5), per_page=6)
    assert all(c["row"] not in (2, 3) for c in ctl) and len({c["row"] for c in ctl}) == len(ctl)
    rows = sorted(c["row"] for c in ctl)
    assert all(b - a > 1 for a, b in zip(rows, rows[1:]))                                                 # no two controls in neighbouring rows
    third = [c for c in ctl if c["sub"] == "third"]
    assert len(third) == 1 and third[0]["row"] == 4 and {third[0]["A"], third[0]["B"]} == {"$R(a)$", "$R(b)$"} and third[0][third[0]["truth"]] == "$R(a)$"
    for c in ctl:
        if c["sub"] in ("near", "ends", "other"):
            assert AR.norm(c[c["truth"]]) == AR.norm(c["key"]) and AR.norm(c["A"]) != AR.norm(c["B"])
        if c["sub"] == "neither":
            assert c["truth"] == "neither" and AR.norm(c["key"]) not in (AR.norm(c["A"]), AR.norm(c["B"]))


def test_rows_read_in_from_another_page_are_shown():
    T = [W("erstens", 1, 1), F("$A$", 1, 2), W("zusatz", 7, 1, pg="Q"), F("$B$", 7, 2, pg="Q"), W("zweitens", 2, 1)]
    R = AR.rows_in_order(T, "P")
    assert [lab for lab, idx in R] == ["l01", "+l07", "l02"] and R[1][1] == [2, 3]
    assert AR.row_text(T, R[1][1], at={3: 9}) == "zusatz ⟦9⟧" and AR.row_text(T, R[0][1]) == "erstens $A$"
    assert AR.ordinal(T, "P", 3) == 1 and AR.ordinal(T, "P", 1) == 1


def test_answers_and_the_rule():
    assert [AR.kind_of(x) for x in ("A", " b ", "`either`", "Neither.", "", "C")] == ["A", "B", "either", "neither", "no answer", "no answer"]
    arg = lambda a: dict(opus=dict(answer=a, certainty="80", formula="-", reason=""))
    row = dict(sub="long", first_is="B", argument=arg("A"))
    assert AR.decide(row, ["opus"])[0] == "second reading printed, as doubtful"
    assert AR.decide(dict(row, argument=arg("B")), ["opus"]) == ("as it was", "the argument requires the first reading; the formula stays marked as doubtful, since the two readers of the ink differ")
    assert AR.decide(dict(row, sub="short", argument=arg("B")), ["opus"]) == ("as it was", "the argument requires the first reading")
    assert AR.decide(dict(row, argument=arg("either")), ["opus"]) == ("as it was", "the argument does not decide")
    assert AR.decide(dict(row, argument=arg("neither")), ["opus"]) == ("as it was", "the argument fits neither reading")
    assert AR.decide(row, [])[0] == "as it was"                                                           # no reader counts: nothing changes
    two = dict(sub="long", first_is="A", argument=dict(opus=dict(answer="B"), sonnet=dict(answer="A")))
    assert AR.decide(two, ["opus", "sonnet"]) == ("as it was", "the readers of the argument differ")

    class a: min_decided, share, max_forced = 15, 0.9, 2
    v = dict(made_decided=20, made_right=18, neither_chose_one=2)
    assert AR.counts(v, a) and not AR.counts(dict(v, made_right=17), a) and not AR.counts(dict(v, made_decided=14, made_right=14), a) and not AR.counts(dict(v, neither_chose_one=3), a)


def test_the_outcome_in_a_token_list():
    T = page()
    lists = dict(P=dict(page=40, run="N79", tokens=T)); asked = AR.asked_places(lists)
    for x, d in zip(asked, ("second reading printed, as doubtful", "second reading printed, as doubtful")):
        x["decision"] = d
    out, done = AR.apply_outcome(T, "P", asked)
    assert done == ["p040_l02_f1", "p040_l03_f1"]
    long_, short = [t for t in out if t["row"] == 2][-1], [t for t in out if t["row"] == 3][-1]
    assert long_["text"] == "$P(y) \\to Q(x)$" and long_["arbiter"]["was"] == "$P(x) \\to Q(x)$" and long_["cert"] == 90
    assert short["text"] == "$y$" and short["cert"] == 70 and T[11]["text"] == "$P(x) \\to Q(x)$"        # the list given is not changed
    again, done2 = AR.apply_outcome(out, "P", asked)
    assert done2 == [] and again == out                                                                   # the first reading no longer stands there: nothing is done twice
    asked[0]["decision"] = "as it was"
    assert AR.apply_outcome(T, "P", asked)[1] == ["p040_l03_f1"]
    import marks_argument as MA
    assert MA.piece(long_) == "[$P(y) \\to Q(x)$ ?]" and MA.piece(short) == "[$y$ ?]"                      # both are printed as doubtful


def test_the_section_of_a_page():
    rd = dict(opus=dict(made_decided=20, made_controls=28, made_right=19, neither_chose_one=1, neither_controls=6))
    A = dict(arbiter=dict(by=AR.BY, readers=rd, counting=["opus"], places=[
        dict(name="p040_l02_f1", row=2, pg="P", ord=1, sub="long", first="$P(x)$", second="$P(y)$", first_is="B", found=True, decision="second reading printed, as doubtful", why="w1",
             argument=dict(opus=dict(answer="A", certainty="85", formula="-"))),
        dict(name="p040_l03_f1", row=3, pg="P", ord=1, sub="short", first="$x$", second="$y$", first_is="A", found=False, decision="as it was", why="w2",
             argument=dict(opus=dict(answer="neither", certainty="60", formula="$z$")))]))
    S = AR.arbiter_section(A)
    assert S[0].startswith("## Formulas that two readers typed differently") and "2 places, the second reading printed at 1" in S[2] and "the true one at 19" in S[2]
    assert "| l02 | $P(x)$ | $P(y)$ | second (85) | second | w1 |" in S and "| l03 | $x$ | $y$ | neither (60): $z$ | first | w2 |" in S
    assert AR.arbiter_section({}) == []


def test_the_table_of_the_second_reading_says_which_is_printed():
    import collate as C
    T = [t for t in page() if not t.get("third")]                                                         # a page without a third look: the table has three columns
    lists = dict(P=dict(page=40, run="N79", tokens=T)); asked = AR.asked_places(lists)
    asked[0]["decision"] = "second reading printed, as doubtful"; asked[1]["decision"] = "as it was"
    out, done = AR.apply_outcome(T, "P", asked)
    sec = C.second_reading_section(dict(tokens=out, second_formula_reading=dict(by="a second reader")))
    row = next(ln for ln in sec if ln.startswith("| l02 |"))
    assert row == "| l02 | $P(x) \\to Q(x)$ | $P(y) \\to Q(x)$ (printed: the reader of the argument requires it, see below) |"
    assert any("first reading (printed, unless the second is marked so)" in ln for ln in sec)
    before = C.second_reading_section(dict(tokens=T, second_formula_reading=dict(by="a second reader")))
    assert "| l02 | $P(x) \\to Q(x)$ | $P(y) \\to Q(x)$ |" in before and any("first reading (printed)" in ln for ln in before)
    four = C.second_reading_section(dict(tokens=AR.apply_outcome(page(), "P", asked)[0], second_formula_reading=dict(by="a second reader")))
    assert any(ln.startswith("| l02 | $P(x) \\to Q(x)$ | $P(y) \\to Q(x)$ (printed: the reader of the argument requires it, see below) |") for ln in four)   # with a third look on the page too


def test_with_the_ink_only_some_kinds_are_asked_and_a_control_changes_one_alphabet():
    T = page() + [F("$\\mathfrak{A}(x) \\to B(x)$", 9, 3, second="$A(x) \\to B(x)$")]                     # one more place: the alphabet of a letter alone
    lists = dict(P=dict(page=40, run="N79", tokens=T))
    names = lambda kinds: [x["name"] for x in AR.asked_places(lists, kinds)]
    assert names(None) == ["p040_l02_f1", "p040_l03_f1", "p040_l09_f2"]                                   # as before: every open place, the short one too
    assert names(["signs"]) == ["p040_l02_f1"] and names(["style"]) == ["p040_l09_f2"] and names(["signs", "style"]) == ["p040_l02_f1", "p040_l09_f2"]
    rng = random.Random(5); truth = AR.signs("$\\mathfrak{A}(x) \\to B(x)$")
    assert AR.show(AR.style_decoy(truth, rng, german=False)) == "$A(x)\\to B(x)$"                         # the German letter in Latin script
    assert AR.show(AR.style_decoy(truth, rng, german=True)) == "$\\mathfrak A(x)\\to\\mathfrak B(x)$"     # the Latin capital in German script
    assert AR.style_decoy(AR.signs("$a + b = c$"), rng) is None                                           # no capital, no German letter: no such control
    twice = AR.style_decoy(AR.signs("$A \\to (A \\& B)$"), random.Random(1), german=True)
    assert AR.show(twice) in ("$\\mathfrak A\\to(\\mathfrak A\\&B)$", "$A\\to(A\\&\\mathfrak B)$")        # a letter changes wherever it stands


def test_with_the_ink_the_first_reading_found_loses_its_mark():
    import collate as C
    arg = lambda a, c="85": dict(opus=dict(answer=a, certainty=c, formula="-", reason=""))
    row = dict(sub="long", first_is="B", argument=arg("B"))
    assert AR.decide(row, ["opus"], ink=True) == (AR.FIRST_SEEN, "the reader found the first reading in the ink")
    assert AR.decide(dict(row, argument=arg("B", "70")), ["opus"], ink=True) == ("as it was", "the reader found the first reading in the ink, with certainty under 80")
    assert AR.decide(dict(row, argument=arg("A")), ["opus"], ink=True)[0] == "second reading printed, as doubtful"
    assert AR.decide(dict(row, argument=arg("A", "")), ["opus"], ink=True)[0] == "as it was"              # no certainty given: not acted on
    assert AR.decide(dict(row, argument=arg("either")), ["opus"], ink=True) == ("as it was", "the photograph does not decide")
    assert AR.decide(dict(row, argument=arg("neither")), ["opus"], ink=True)[0] == "as it was" and AR.decide(row, [], ink=True) == ("as it was", "no reader counts")
    assert AR.decide(row, ["opus"])[0] == "as it was"                                                     # without the ink the argument lifts no doubt (H92)
    T = [t for t in page() if not t.get("third")]
    lists = dict(P=dict(page=40, run="N79", tokens=T)); asked = AR.asked_places(lists, ["signs"])
    asked[0]["decision"] = AR.FIRST_SEEN
    out, done = AR.apply_outcome(T, "P", asked, by=AR.BY_INK)
    t = [t for t in out if t["row"] == 2][-1]
    assert done == ["p040_l02_f1"] and t["text"] == "$P(x) \\to Q(x)$" and t["seen"]["settles"] and C.settled(t) and not C.settled([t for t in T if t["row"] == 2][-1])
    assert AR.apply_outcome(out, "P", asked, by=AR.BY_INK)[0] == out                                      # a second run marks the same
    asked[0]["decision"] = "as it was"
    assert not any(t.get("seen") for t in AR.apply_outcome(out, "P", asked, by=AR.BY_INK)[0])             # and an outcome of the round without it takes the mark's lifting back
    assert any(t.get("seen") for t in AR.apply_outcome(out, "P", asked, by="another round (H100)")[0])    # another round leaves this round's marks alone
    import marks_argument as MA
    assert MA.piece(t) == "$P(x) \\to Q(x)$" and MA.piece([t for t in T if t["row"] == 2][-1]) == "[$P(x) \\to Q(x)$ ?]"
    sec = C.second_reading_section(dict(tokens=out, second_formula_reading=dict(by="a second reader")))
    assert "1 a reader who had both typings, the argument and the photograph found in the ink as the first reader typed it, and it is printed plain" in sec[0]
    assert "0 are printed as doubtful" in sec[0]
    rd = dict(opus=dict(made_decided=16, made_controls=17, made_right=16, neither_chose_one=0, neither_controls=3))
    A = dict(arbiter_ink=dict(by=AR.BY_INK, ink=True, readers=rd, counting=["opus"], places=[
        dict(name="p040_l02_f1", row=2, pg="P", ord=1, sub="long", first="$P(x)$", second="$P(y)$", first_is="B", found=True, decision=AR.FIRST_SEEN, why="w1",
             argument=dict(opus=dict(answer="B", certainty="90", formula="-")))]))
    S = AR.arbiter_section(A, ink=True)
    assert S[0] == "## Formulas that two readers typed differently, before a reader with the argument and the photograph" and AR.arbiter_section(A) == []
    assert "1 places, the first reading printed plain at 1, the second reading printed at 0" in S[2] and "| l02 | $P(x)$ | $P(y)$ | first (90) | first, plain | w1 |" in S


def test_one_name_on_several_rows_is_one_decision():
    row = lambda a, first_is="A": dict(first="$\\mathfrak{A}(x) \\to B(x)$", second="$A(x) \\to B(x)$", first_is=first_is, argument=dict(opus=dict(answer=a, certainty="90")))
    sign = dict(first="$P(x) \\to Q(x)$", second="$P(y) \\to Q(x)$", first_is="A", argument=dict(opus=dict(answer="B", certainty="90")))
    good = dict(opus=dict(style=[4, 4, 4], style_true_german=[2, 2], style_true_latin=[2, 2]))
    six = [row("A")] * 5 + [row("either")]
    name, met, why = AR.name_rule(six + [sign], good, ["opus"])
    assert len(name) == 6 and met and why == ""                                                           # five of six the same, none for the other side; a sign place is no part of it
    assert not AR.name_rule([row("A")] * 5 + [row("B")], good, ["opus"])[1]                               # one answer for the other side
    assert not AR.name_rule([row("A")] * 4 + [row("either")] * 2, good, ["opus"])[1]                      # fewer than five in six
    assert AR.name_rule([row("A")] * 3 + [row("B", first_is="B")] * 3, good, ["opus"])[1]                 # the side counts, not the letter it was shown under
    one_way = dict(opus=dict(style=[4, 4, 3], style_true_german=[2, 2], style_true_latin=[2, 1]))
    assert AR.name_rule(six, one_way, ["opus"])[1]
    assert not AR.name_rule(six, dict(opus=dict(style=[4, 4, 2], style_true_german=[2, 2], style_true_latin=[2, 0])), ["opus"])[1]   # the alphabet controls failed
    assert not AR.name_rule(six, dict(opus=dict(style=[4, 3, 3], style_true_german=[2, 0], style_true_latin=[2, 3])), ["opus"])[1]   # never right in one direction
    assert AR.name_rule(six, good, []) == (six, False, "no reader counts") and AR.name_rule([sign], good, ["opus"])[0] == []


def test_each_sitting_gated_by_itself_and_end_controls_in_both_directions():
    class a: per_sitting = 1
    w = dict(made_controls=8, made_decided=7, made_right=7, neither_controls=2, neither_chose_one=1)
    assert AR.sitting_counts(w, a)                                                                        # one of its controls wrong
    assert not AR.sitting_counts(dict(w, made_right=6), a)                                                # two
    assert not AR.sitting_counts(dict(w, made_decided=3, made_right=3, neither_chose_one=0), a)           # chose at fewer than half
    truth = AR.signs("$P(x) \\to Q(x) \\& R(x)$"); rng = random.Random(3); runs = [("right", ("\\vee", "S"))]
    for _ in range(20):
        assert len(AR.ends_decoy(truth, runs, rng, longer=True)) > len(truth) > len(AR.ends_decoy(truth, runs, rng, longer=False))
    assert AR.ends_decoy(truth, [], rng, longer=True) is None                                             # no real run to add: no such control


def test_the_two_directions_of_an_end_are_measured_apart():
    ctl = lambda i, truth, A, B: dict(id=i, kind="control", sub="ends", truth=truth, A=A, B=B)
    places = [ctl(1, "A", "$P(x)$", "$P(x) \\to Q$"), ctl(2, "B", "$P(x) \\to Q$", "$P(x)$"), ctl(3, "A", "$P(x) \\to Q$", "$P(x)$"),
              dict(id=4, kind="asked", A="$R(a)$", B="$R(a) \\vee S$"), dict(id=5, kind="asked", A="$R(a) \\vee S$", B="$R(a)$"), dict(id=6, kind="asked", A="$R(a)$", B="$R(b)$")]
    rows = [dict(id=4), dict(id=5), dict(id=6)]
    st, held = AR.ends_rule(rows, places, {1: "B", 2: "A", 3: "A", 4: "B", 5: "B", 6: "A"})
    assert st == dict(longer=2, shorter=0, longer_controls=2, shorter_controls=1)                         # twice it took a run that is not there
    assert [(r["id"], d) for r, d in held] == [(4, "longer")]                                             # its choice of a longer typing is not acted on; of a shorter one it is
    st, held = AR.ends_rule(rows, places, {1: "A", 2: "A", 3: "B", 4: "B", 5: "B", 6: "A"})
    assert st["longer"] == 1 and st["shorter"] == 1 and held == []                                        # once each way: under the limit


def test_what_stands_next_to_an_extra_run():
    T = [W("also", 5, 1), F("$P(x)$", 5, 2, second="$P(x) \\to Q(a)$"), F("$\\to Q(a) \\vee R$", 5, 3), W("und", 5, 4),
         F("$S(y)$", 6, 1, second="$a = b \\& S(y) \\to T$"), W("gilt", 6, 2)]
    runs = AR.extra_runs(T, "P", 1, "$P(x)$", "$P(x) \\to Q(a)$")
    assert [(s, k) for s, _, k in runs] == [("right", "same formula")]                                    # the run stands in the text as the next formula
    runs = AR.extra_runs(T, "P", 4, "$S(y)$", "$a = b \\& S(y) \\to T$")
    assert [(s, k) for s, _, k in runs] == [("left", "edge"), ("right", "word")]                          # the row begins there; a word follows
    assert AR.extra_runs(T, "P", 1, "$P(x) \\to Q(a)$", "$P(x)$") == []                                   # the first is the longer: nothing to print twice


def test_an_extra_run_behind_a_comma_or_inside_a_label_and_a_place_that_is_the_same_signs():
    """H107, after the other worker's note 126: two longer readings were printed beside ink they repeat."""
    T = [W("nämlich", 5, 1), F("$A \\to B$", 5, 2, second="$A \\to B, B \\to (Ea) C$"), W(",", 5, 3), F("$B \\to (Ea) C$", 5, 4),
         W("a)", 6, 1), F("$1 = 0'$", 6, 2, second="$a) 1 = 0'$"), W("usw.", 6, 3),
         F("$P$", 7, 1, second="$P \\to Q$"), W("⟨…⟩", 7, 2), F("$\\to Q$", 7, 3)]
    assert [(s, k) for s, _, k in AR.extra_runs(T, "P", 1, T[1]["text"], T[1]["second"]["text"])] == [("right", "same formula")]      # behind the comma
    assert [(s, k) for s, _, k in AR.extra_runs(T, "P", 5, T[5]["text"], T[5]["second"]["text"])] == [("left", "same word")]          # the label
    assert [(s, k) for s, _, k in AR.extra_runs(T, "P", 7, T[7]["text"], T[7]["second"]["text"])] == [("right", "same formula")]      # behind an unread place
    assert AR.signs("$\\left\\{ A \\to B \\right.$") == ["\\{", "A", "\\to", "B"] and AR.signs("$A. B$") == ["A", ".", "B"]             # no point for TeX's invisible delimiter
    place = dict(name="p001_l05_f1", decision="second reading printed, as doubtful", why="found", pname="P", pg="P", row=5, ord=1, sub="long", first=T[1]["text"], second=T[1]["second"]["text"])
    out, done = AR.apply_outcome(T, "P", [place]); assert done == ["p001_l05_f1"] and out[1]["text"] == place["second"]
    T[1]["second"] = dict(text=place["second"], same=True, divided=dict(first=2, second=1, joined=1))        # as formula_check marks it now
    out, done = AR.apply_outcome(T, "P", [place]); assert done == [] and out[1]["text"] == "$A \\to B$" and "arbiter" not in out[1]


def test_a_reader_of_another_make_confirms_or_the_decision_is_taken_back():
    row = lambda name, ans, cert, first_is="A", why="": dict(name=name, first_is=first_is, argument=dict(sonnet=dict(answer=ans, certainty=str(cert))), why=why)
    place = lambda name, dec: dict(name=name, decision=dec, why="the reader found it", pname="P", pg="P", row=1, ord=1, sub="long", first="$a$", second="$b$")
    o1 = dict(places=[place("p001_l01_f1", AR.FIRST_SEEN), place("p001_l02_f1", AR.FIRST_SEEN), place("p001_l03_f1", "second reading printed, as doubtful"),
                      place("p001_l04_f1", "as it was"), place("p001_l05_f1", AR.FIRST_SEEN), place("p001_l06_f1", "second reading printed, as doubtful"),
                      place("p001_l07_f1", AR.FIRST_SEEN), place("p001_l08_f1", AR.FIRST_SEEN)])
    rows = [row("p001_l01_f1", "A", 90), row("p001_l02_f1", "B", 60), row("p001_l03_f1", "A", 85, first_is="B"), row("p001_l04_f1", "B", 99),
            row("p001_l05_f1", "either", 50), row("p001_l06_f1", "neither", 70), row("p001_l07_f1", "B", 95, why="the sitting that had this place did not pass its controls")]
    C = {c["name"][6:8]: c for c in AR.confirm(rows, {"annotations/x/outcome.json": o1})}
    assert sorted(C) == ["01", "02", "03", "05", "06", "07", "08"]                                         # the place the round left as it was is not looked at
    assert C["01"]["status"] == "confirmed" and C["03"]["status"] == "confirmed" and C["03"]["now"] == "second"
    assert C["02"]["status"] == "taken back" and C["02"]["now"] == "second"                               # the other typing, whatever the certainty
    assert C["05"]["status"] == "stands" and C["06"]["status"] == "taken back"                           # either leaves it; neither takes it back
    assert C["07"]["status"] == "not checked" and C["08"]["status"] == "not checked" and C["08"]["now"] == "not asked"
    held = AR.confirm([row("p001_l02_f1", "B", 90, why="the reader chose the longer typing, and at the controls it chose a wrong longer one too often")], {"o": o1})
    assert [c["status"] for c in held if c["name"] == "p001_l02_f1"] == ["not checked"]                  # the ends rule: such a choice takes nothing back
    named = AR.confirm(rows, {"annotations/x/outcome.json": o1}, name_rows=[rows[0], rows[1]])           # one name on two rows: taken back on both
    assert [c["status"] for c in named[:2]] == ["taken back", "taken back"]
    check = dict(round="H103", model="claude-sonnet-5-6", places=list(C.values()))
    out, note = AR.taken_back(o1, check, "annotations/x/outcome.json")
    D = {x["name"][6:8]: x for x in out["places"]}
    assert D["02"]["decision"] == "as it was" and "taken back" in D["02"]["why"] and D["06"]["decision"] == "as it was"
    assert D["01"]["decision"] == AR.FIRST_SEEN and "chose the same typing (H103)" in D["01"]["why"] and D["04"]["why"] == "the reader found it"
    assert note == dict(round="H103", model="claude-sonnet-5-6", looked_at=7, confirmed=2, taken_back=2, other=3)
    assert AR.taken_back(o1, check, "annotations/y/outcome.json") == (o1, None) and AR.taken_back(o1, None, "x") == (o1, None)

