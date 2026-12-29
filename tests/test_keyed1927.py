"""scripts/ms1927/keyed.py: whose formula the key has where two typings differ.  Made-up formulas only."""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
os.environ.setdefault("GB_NO_1927", "1")
import keyed as KY
from formulas import fnorm

K = lambda x: tuple(fnorm(x))


def test_letters_in_two_styles_are_judged_one_by_one():
    F, S = K(r"$\mathfrak{a} + \mathfrak{b} = c$"), K("$a + b = c$")
    assert KY.letter_votes(F, S, K(r"$\mathfrak{a} + \mathfrak{b} = c$")) == ["first", "first"]
    assert KY.letter_votes(F, S, K(r"$a + \mathfrak{b} = c$")) == ["second", "first"]
    assert KY.letter_votes(F, S, K(r"$x \to \mathfrak{a} + b = c \to y$")) == ["first", "second"]        # the key has more around it
    assert KY.letter_votes(F, S, K(r"$\mathcal{a} + b$")) == ["another", "second"]
    assert KY.letter_votes(F, S, K("$x = y$")) == ["not there", "not there"]


def test_a_place_against_the_key():
    r = KY.judge_place(K(r"$\mathfrak{a} + b = c \to d$"), r"$\mathfrak{a} + b = c \to d$", r"$a + b = c \to d$")
    assert r["kind"] == "style" and r["key"] == "first" and r["style"] == "first" and r["long"] and r["first_german"] == 1 and r["second_german"] == 0
    r = KY.judge_place(K("$a + b = c$"), r"$\mathfrak{a} + b$", "$a + b$")                               # the key has more; the letter is the second's
    assert r["key"] == "neither" and r["style"] == "second" and r["nearer"] == "second" and not r["long"]
    r = KY.judge_place(K(r"$A \to B \lor C$"), r"$A \to B \lor C$", r"$A \to B$")
    assert r["kind"] == "ends" and r["longer"] == "first" and r["key_has"] == "the longer" and r["key"] == "first"
    r = KY.judge_place(K(r"$A \to B$"), r"$A \to B \lor C$", r"$A \to B$")
    assert r["key_has"] == "the shorter" and r["key"] == "second"
    r = KY.judge_place(K(r"$(x) A \to B \lor C \lor D$"), r"$A \to B$", r"$A \to B \lor C$")
    assert r["longer"] == "second" and r["key_has"] == "the longer whole, and more" and r["nearer"] == "second"
    r = KY.judge_place(K(r"$A \to B \lor C$"), r"$A \to B \lor C \lor D$", r"$A \to B$")
    assert r["key_has"] == "more than the shorter, less than the longer"
    r = KY.judge_place(K(r"$A \to B$"), r"$A \to C$", r"$A \to D$", third=r"$A \to B$")
    assert r["kind"] == "signs" and r["key"] == "neither" and r["nearer"] == "as near" and r["third"] == "key" and r["third_nearest"]


def test_sums_hold_numbers_only():
    rs = [KY.judge_place(K(r"$\mathfrak{a} + b = c \to d$"), r"$\mathfrak{a} + b = c \to d$", r"$a + b = c \to d$"),
          dict(KY.judge_place(K(r"$A \to B$"), r"$A \to B \lor C$", r"$A \to B$"), argument="first"),
          dict(kind="agreed", long=True, key="first"), dict(kind="agreed", long=False, key="neither"), dict(kind="none", long=True, key="first")]
    s = KY.sums(rs)
    assert s["long"]["two readings the same"] == dict(formulas=1, as_the_key=1) and s["all"]["two readings the same"] == dict(formulas=2, as_the_key=1)
    assert s["long"]["differ in: style"]["style: the key has the first"] == 1 and s["long"]["differ in: style"]["letter: first"] == 1
    assert s["long"]["differ in: ends"]["the first is longer; the key has the shorter"] == 1 and s["long"]["differ in: ends"]["argument required the first: key = second"] == 1
    assert s["short"]["differ in: any"] == {} and s["short"]["two readings the same"] == dict(formulas=1, as_the_key=0)
    assert s["all"]["differ in: any"]["places"] == 2
    flat = lambda d: [x for v in d.values() for x in (flat(v) if isinstance(v, dict) else [v])]
    assert all(isinstance(x, int) for x in flat(s))


def test_the_style_rule_is_decided_from_sums_and_marks_only_long_formulas_that_differ_in_style_alone():
    import style_rule as SR, collate as C
    d = SR.decide({"places": 26, "letter: first": 34, "letter: not there": 1})
    assert d["met"] and d["share_first"] == 1.0 and d["letters_the_draft_has"] == 34 and not d["collator_unsafe"]
    assert not SR.decide({"places": 19, "letter: first": 34})["met"]                                     # too few places
    assert not SR.decide({"places": 30, "letter: first": 16, "letter: second": 4})["met"]               # 80 %, and the second's at 20 %
    assert SR.decide({"places": 30, "letter: first": 12, "letter: second": 8})["collator_unsafe"] and not SR.decide({})["met"]
    tok = lambda text, second, same=False, **kw: dict(dict(text=text, row=1, k=1, struck=False, cert=90, second=dict(text=second, same=same)), **kw)
    T = [tok(r"$\mathfrak{a} + b = c$", "$a + b = c$"), tok(r"$\mathfrak{a} + b$", "$a + b$"),            # long and style only; short
         tok(r"$\mathfrak{a} + b = c$", "$a + b = d$"), tok(r"$\mathfrak{a} + b = c \to d$", "$a + b = c$"),   # a sign; where it ends, and style
         tok("$a + b = c$", "$a + b = c$", same=True), tok("$a + b = c$", None), tok(r"$\mathfrak{a} + b = c$", "$a + b = c$", struck=True)]
    assert [SR.style_only(t) for t in T] == [True, False, False, False, False, False, False]
    assert C.collated_text([T[0]], lambda _: None) == r"[$\mathfrak{a} + b = c$?]"
    assert SR.apply_rule(T) == (1, 0) and T[0]["second"]["style_only"] and "style_only" not in T[2]["second"]
    assert C.settled(T[0]) and not C.settled(T[2]) and C.collated_text([T[0]], lambda _: None) == r"$\mathfrak{a} + b = c$"
    assert C.collated_text([T[2]], lambda _: None) == r"[$\mathfrak{a} + b = c$?]"
    sec = "\n".join(C.second_reading_section(dict(tokens=T, second_formula_reading=dict(by="a second reader"), style_rule=dict(first=34, letters=34))))
    assert "1 differs from the second reading only in the style of letters (German or Latin) and is printed plain" in sec and "34 of 34 such letters" in sec
    assert "of the other 4, 1 differs" in sec and "3 are printed as doubtful" in sec
    assert SR.apply_rule(T) == (1, 0)                                                                    # a second run marks the same
    # a name typed as one command over several letters is one decision about one name: its formula keeps the mark (H98)
    G = [tok(r"$\mathfrak{Abc}(x) \to y$", r"$Abc(x) \to y$"), tok(r"$\mathfrak{A}\mathfrak{b}\mathfrak{c}(x) \to y$", r"$Abc(x) \to y$"),
         tok(r"$\mathfrak{Abc}(\mathfrak{x}) \to y$", r"$\mathfrak{Abc}(x) \to y$")]
    assert [SR.style_only(t) for t in G] == [False, True, True] and SR.group_name(G[0]["text"], G[0]["second"]["text"])
    assert SR.apply_rule(G) == (2, 0) and not C.settled(G[0]) and C.collated_text([G[0]], lambda _: None) == r"[$\mathfrak{Abc}(x) \to y$?]"


def test_a_verdict_is_found_also_where_a_later_stage_settled_the_place():
    import arbiter as AR
    tok = lambda text, row, k, **kw: dict(dict(text=text, row=row, k=k, struck=False, cert=90), **kw)
    T = [tok("so", 1, 1), tok("$a + b = c$", 1, 2, second=dict(text="$a + b = d$", same=False), third_typing=dict(text="$a + b = c$", clears=True)),
         tok("$x \\to y \\to z$", 1, 3, second=dict(text="$x \\to y$", same=False)), tok("$p + q = r$", 2, 1, second=dict(text="$p + q = s$", same=False))]
    lists = dict(P=dict(page=7, tokens=T))
    V = {"p007_l01_f1": dict(first="$a + b = c$", argument="first"), "p007_l01_f2": dict(first="$x \\to y \\to z$", argument="second"),
         "p007_l02_f1": dict(first="$p + q = t$", argument="first")}                                  # the last: another first reading than H92 asked about
    assert KY.place_names(lists, V, AR) == {("P", 1): "p007_l01_f1", ("P", 2): "p007_l01_f2"}
    assert [p["name"] for p in AR.asked_places(lists)] == ["p007_l01_f2", "p007_l02_f1"]               # the settled one is not among the places to ask


def test_how_an_agreed_formula_differs_from_the_draft():
    import keyed as K
    from formulas import fnorm
    f = lambda t: fnorm(t)
    assert K.off_the_key(f("$A \\to B$"), f("$A \\to B$")) is None
    assert K.off_the_key(f("$\\mathfrak{A} \\to B$"), f("$A \\to B$")) == "style"
    assert K.off_the_key(f("$A \\to B \\to C$"), f("$A \\to B$")) == "ends" and K.off_the_key(f("$\\mathfrak{A} \\to B \\to C$"), f("$A \\to B$")) == "ends and style"
    assert K.off_the_key(f("$A \\to B$"), f("$A \\vee B$")) == "signs: 1" and K.off_the_key(f("$A \\to B \\to C$"), f("$a \\vee b \\vee c \\vee d$")) == "signs: 4+"
