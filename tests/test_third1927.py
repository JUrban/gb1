"""The third, blind typing of formulas two readers typed differently (scripts/ms1927/third.py)."""
import json, os, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src"]
import third as T


def tok(text, row=1, k=None, cert=None, second=None, struck=False):
    return dict(text=text, row=row, k=k, cert=cert, struck=struck, **({"second": second} if second is not None else {}))


def test_the_row_is_given_without_any_formula():
    toks = [tok("also", k=1), tok("$A \\to B$", k=2, cert=90), tok("und", k=3), tok("¤", k=4), tok("weg", k=5, struck=True), tok("$C$", k=6, cert=90, struck=True)]
    assert T.row_words(toks, range(6), 1) == "also ¤ und ◌ ~~weg ◌~~"


def test_a_place_is_read_from_the_start_of_the_note():
    assert T.place_of("(410-980, 1500) the bar is short") == (410, 980, 1500)
    assert T.place_of("(410, 1500)") == (410, 410, 1500)
    assert T.place_of("hard to read") is None
    x = dict(stretch=[400, 1000], row_y=[1450, 1560])
    assert T.at_place(x, "(410-980, 1500)") is True
    assert T.at_place(x, "(1300-1700, 1500)") is False          # the next formula of the row
    assert T.at_place(x, "(410-980, 1900)") is False            # another row
    assert T.at_place(x, "no place given") is None


def test_whose_sign_the_third_typing_has_where_the_first_two_differ():
    assert T.sides("$A \\to B \\lor C$", "$A \\to B \\& C$", "$A \\to D \\lor C$") == "first"
    assert T.sides("$A \\to B \\lor C$", "$A \\to B \\& C$", "$A \\to D \\& C$") == "second"
    assert T.sides("$A \\to B \\lor C$", "$D \\to B \\& C$", "$A \\to B \\& C$") == "mixed"
    assert T.sides("$A \\to B \\lor C$", "$A \\to B$", "$A \\to B \\lor C$") is None


def test_the_mark_comes_off_only_for_the_printed_formula_typed_at_the_place_by_a_counting_reader():
    x = dict(outcome="first", at_place=True)
    assert T.decide(x, True)[0] == "doubt mark off"
    assert T.decide(x, False)[0] == "stays doubtful"
    assert T.decide(dict(outcome="first", at_place=False), True)[0] == "stays doubtful"
    assert T.decide(dict(outcome="first", at_place=None), True)[0] == "doubt mark off"      # no place given: the typing itself is the evidence
    for o in ("second", "another", "none typed"):
        assert T.decide(dict(outcome=o, at_place=True), True)[0] == "stays doubtful"


def test_the_outcome_is_entered_only_where_the_first_reading_still_stands():
    sec = dict(text="$A \\to C$", same=False)
    toks = [tok("so", k=1), tok("$A \\to B$", k=2, cert=90, second=sec), tok("$X \\lor Y \\lor Z$", row=2, k=1, cert=90, second=dict(text="$X \\lor Y$", same=False))]
    P = [dict(pname="p", pg="p", row=1, ord=1, first="$A \\to B$", second="$A \\to C$", third="$A\\to B$", outcome="first", decision="doubt mark off", name="a"),
         dict(pname="p", pg="p", row=2, ord=1, first="$X \\lor Y \\lor W$", second="$X \\lor Y$", third="$X \\lor Y \\lor W$", outcome="first", decision="doubt mark off", name="b"),
         dict(pname="q", pg="q", row=1, ord=1, first="$A \\to B$", second="$A \\to C$", third="$A \\to B$", outcome="first", decision="doubt mark off", name="c")]
    out, done = T.apply_outcome(toks, "p", P)
    assert done == ["a"] and out[1]["third_typing"]["clears"] is True and out[1]["third_typing"]["same"] == "first"
    assert "third_typing" not in out[2] and "third_typing" not in toks[1]
    import collate as C
    assert C.settled(out[1]) and not C.settled(out[2])


def test_the_argument_readers_verdict_is_read_by_whose_formula_it_took():
    with tempfile.TemporaryDirectory() as d:
        json.dump(dict(asked=[dict(name="a", first="$A$", first_is="B", argument=dict(opus=dict(answer="B", certainty="90"))),
                              dict(name="b", first="$B$", first_is="B", argument=dict(opus=dict(answer="A", certainty="70"))),
                              dict(name="c", first="$C$", first_is="A", argument=dict(opus=dict(answer="either", certainty="")))]), open(f"{d}/s.json", "w"))
        V = T.verdicts(f"{d}/s.json")
    assert (V["a"]["argument"], V["a"]["certainty"]) == ("first", 90) and V["b"]["argument"] == "second" and (V["c"]["argument"], V["c"]["certainty"]) == ("either", None)


def test_letters_and_their_style_are_counted_apart():
    assert T.style_class("$\\mathfrak{A} \\to B$") == "german" and T.style_class("$A \\to (Ex) B(x)$") == "latin" and T.style_class("$a = b \\to b = a$") == "none"
    assert T.plain("$\\mathfrak{A} \\to \\mathfrak{B}$") == T.plain("$A \\to B$") and T.plain("$A \\to B$") != T.plain("$A \\to C$")
    x = dict(outcome="first", at_place=True, style_only=True)
    assert T.decide(x, True, styles_kept=False)[0] == "stays doubtful" and T.decide(x, True, styles_kept=True)[0] == "doubt mark off"
    assert T.decide(dict(outcome="first", at_place=True, style_only=False), True, styles_kept=False)[0] == "doubt mark off"
    assert T.passes(dict(controls_right=6, controls_at_another_place=0, style_mistaken=1), 6) == (True, True)
    assert T.passes(dict(controls_right=5, controls_at_another_place=0, style_mistaken=2), 6) == (False, False)


def test_the_page_says_what_a_third_typing_did():
    import collate as C
    sec = lambda text: dict(text=text, same=False)
    toks = [tok("$A \\to B \\lor C$", k=1, cert=90, second=sec("$A \\to B \\& C$")), tok("$X \\lor Y \\lor Z$", row=2, k=1, cert=90, second=sec("$X \\lor Y \\lor W$")),
            tok("$A \\to (B \\to A)$", row=3, k=1, cert=90, second=dict(text="$A \\to (B \\to A)$", same=True))]
    P = [dict(pname="p", pg="p", row=1, ord=1, first=toks[0]["text"], second="$A \\to B \\& C$", third="$A\\to B\\lor C$", outcome="first", decision="doubt mark off", name="a",
              argument="first", argument_certainty=90),
         dict(pname="p", pg="p", row=2, ord=1, first=toks[1]["text"], second="$X \\lor Y \\lor W$", third="$X \\lor Y$", outcome="another", decision="stays doubtful", name="b",
              argument="first", argument_certainty=70)]
    out, done = T.apply_outcome(toks, "p", P)
    A = dict(tokens=out, second_formula_reading=dict(by="a second reader"),
             third_typing=dict(by=T.BY, reader=dict(sonnet=dict(controls=12, controls_right=9)), places=[dict(x, found=x["name"] in done) for x in P]))
    text = "\n".join(C.second_reading_section(A))
    assert "of the other 2, 1 a third reader who saw neither typing typed as the first, sign for sign, and it is printed plain" in text and "1 are printed as doubtful" in text
    page = "\n".join(T.third_section(A))
    assert "1 at the place" not in page and "the mark taken off at 1" in page and "| l01 |" in page and "printed plain" in page and "| doubtful |" in page and "9 of 12" in page
    before = "\n".join(C.second_reading_section(dict(tokens=toks, second_formula_reading=dict(by="a second reader"))))
    assert "the other 2 are printed as doubtful in the running text, and the second reading is given here." in before


def test_two_typings_that_differ_only_in_where_the_formula_ends():
    import arbiter as AR
    n = AR.norm
    assert T.fit(n("$A \\to B$"), n("$(x) A \\to B \\lor C$")) == 0 and T.fit(n("$A \\to B$"), n("$A \\to C$")) == 1 and T.fit(n("$A$"), n("$A$")) == 0
    assert T.kind_of("$A \\to B \\lor C$", "$A \\to B$") == "only where the formula ends: the first has more"
    assert T.kind_of("$A \\to B$", "$A \\to B \\lor C$") == "only where the formula ends: the second has more"
    assert T.kind_of("$\\mathfrak{A} \\to B$", "$A \\to B$") == "the style of letters only"
    assert T.kind_of("$\\mathfrak{A} \\to B \\lor C$", "$A \\to B$") == "where it ends and the style of letters"
    assert T.kind_of("$A \\to B$", "$A \\to C$") == "signs, the two as long within one sign"
    assert T.kind_of("$A \\to B \\lor C \\lor D$", "$A \\& C$") == "signs, and one is longer"
    assert T.third_says("$A \\to B \\lor C$", "$A \\to B$", "$(x) A \\to B \\lor C$", "another") == "other ends, no sign changed against the first and the second"
    assert T.third_says("$A \\to B$", "$A \\to C$", "$A \\to D \\to D$", "another").startswith("signs changed against both")
    assert T.third_says("$A \\to B$", "$A \\to C$", "$A \\to B$", "first") == "the first, sign for sign"


def test_the_table_of_second_readings_names_what_differs():
    import collate as C
    sec = lambda text: dict(text=text, same=False)
    toks = [tok("$A \\to B \\lor C$", k=1, cert=90, second=sec("$A \\to B$")), tok("$\\mathfrak{A} \\to (B \\to C)$", row=2, k=1, cert=90, second=sec("$A \\to (B \\to C)$")),
            tok("$X \\lor Y \\lor Z$", row=3, k=1, cert=90, second=sec("$X \\lor Y \\lor W$"))]
    text = "\n".join(C.second_reading_section(dict(tokens=toks, second_formula_reading=dict(by="a second reader"))))
    assert "*(no sign differs; the first reading has 2 more at an end)*" in text and "*(the same signs; only the style of letters differs)*" in text
    assert "at the 3 places with a second reading above: 1 in a sign, 1 only in where the formula ends (no sign differs; one reader typed more), 1 only in the style of letters (German or Latin)." in text
    only = "\n".join(C.second_reading_section(dict(tokens=toks[2:], second_formula_reading=dict(by="a second reader"))))
    assert "What the two readings differ in" not in only and "*(" not in only            # a difference of signs needs no note
