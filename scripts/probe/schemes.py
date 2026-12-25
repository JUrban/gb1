"""Candidate "written form" schemes: what a recogniser could be asked to output instead of German spelling.
Shared by the studies of 24/25 Dec 2026 so that their numbers are comparable.  Hypotheses to test, not facts
about the script.

    import sys; sys.path.insert(0, "/project/src"); sys.path.insert(0, "/project/data/agents/_shared")
    from schemes import SCHEMES, reduce_token, reduce_text

A token is lower case, ß written ss, punctuation attached, "¤" = formula.  Only the run of letters inside a token
is reduced; punctuation, digits and "¤" stay.  The N most frequent German words (default 200, as in
src/htr/signs.py) keep their spelling in every scheme: they are written with fixed short forms that a reader knows
by shape.  Pass keep=False to reduce them too.
"""
import re
import sys

sys.path.insert(0, "/project/src")

from htr import signs as _signs
from htr.signs import keep_words


def reduce_word(w):
    """The original sign-level reduction (silent letters), whatever scheme src/htr/signs.py is switched to."""
    if len(w) <= 2 or w in keep_words():
        return w
    return _signs._r1(w) if hasattr(_signs, "_r1") else _signs.reduce_word(w)

VOWELS = "aeiouäöü"
_VRUN = re.compile(f"[{VOWELS}]+")
_END = ("en", "em", "er", "es", "e", "n", "s")


def r0(w):
    """spelling (what the recogniser outputs today)"""
    return w


def r1(w):
    """silent letters removed (src/htr/signs.py: doubled consonants, lengthening h, ie, ck/tz/dt/th/ph); tested earlier: neutral"""
    return reduce_word(w)


def r2(w):
    """r1, then every run of vowels becomes one symbol V (the script shows a vowel by the position or shape of the next consonant, or not at all)"""
    return _VRUN.sub("V", reduce_word(w))


def r3(w):
    """consonant skeleton: r1, then vowels dropped; a vowel run at the start of a word stays as V"""
    s = reduce_word(w)
    m = _VRUN.match(s)
    head = "V" if m else ""
    return head + _VRUN.sub("", s[m.end():] if m else s)


_WORDS = None


def _words():
    """Word forms of the general frequency list (first 300,000 lines), for deciding whether a stem exists on its own."""
    global _WORDS
    if _WORDS is None:
        _WORDS = set()
        with open("/project/data/ext/freq/de_full.txt", encoding="utf-8") as f:
            for k, ln in enumerate(f):
                if k >= 300000:
                    break
                p = ln.split()
                if p:
                    _WORDS.add(p[0].lower().replace("ß", "ss"))
    return _WORDS


def _strip_ending(w):
    """Remove one inflection ending if what is left is itself a word ("probleme" -> "problem", but "problem" stays)."""
    for e in _END:
        if w.endswith(e) and len(w) - len(e) >= 3 and w[: len(w) - len(e)] in _words():
            return w[: len(w) - len(e)]
    return w


def r4(w):
    """r2 after removing one inflection ending (-e -en -em -er -es -n -s) where the rest is itself a word: "problem" and "probleme" share a key"""
    return _VRUN.sub("V", reduce_word(_strip_ending(w)))


SCHEMES = {"r0": r0, "r1": r1, "r2": r2, "r3": r3, "r4": r4}
_TOK = re.compile(r"^([^a-zäöü]*)([a-zäöü]+)([^a-zäöü]*)$")


def reduce_token(tok, scheme, keep=True):
    m = _TOK.match(tok)
    if not m:
        return tok
    lead, w, trail = m.groups()
    if keep and (len(w) <= 2 or w in keep_words()):
        return tok
    return lead + SCHEMES[scheme](w) + trail


def reduce_text(text, scheme, keep=True):
    return " ".join(reduce_token(t, scheme, keep) for t in text.split())


if __name__ == "__main__":
    for t in ["wahrheitsfunktion", "konjunktiven", "probleme", "nicht", "aussagenkalkül,", "(entscheidungsproblem)", "¤", "ihnen", "satz", "sätze"]:
        print(f"{t:26s}", {k: reduce_token(t, k) for k in SCHEMES})
