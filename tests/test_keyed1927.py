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
