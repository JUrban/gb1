"""Sign-level targets: spell a word the way Gabelsberger shorthand writes it.

German spelling carries letters that no outline shows: doubled consonants are written once, the
lengthening h and the e of "ie" are not written, ck/tz/dt/th/ph are one sign each.  A recogniser asked
for the dictionary spelling of an outline has to know the word; asked for what is on the paper it can
read an outline it has never met.  (Heil & Nauwerck 2025 found the same for Swedish Melin shorthand:
targets that approximate a diplomatic transcription beat spelling.)

`reduce_word` maps a spelled word to its key; several words can share a key (war/wahr, man/mann):
that ambiguity is in the script, and the lexicon and language model resolve it (`Members`, used by
the decoder).  The most frequent words are exempt: they are written with signs of their own (Sigel),
which a reader knows by shape, and many of them differ exactly in what the rules remove (in/ihn,
den/denn, das/dass).

Single signs for sch, ch, st, sp, pf, ng, qu and the diphthongs become single output symbols through
the existing unit mechanism (`MERGES`, same format as BPE merges).
"""
from __future__ import annotations

import os
import re

ROOT = "/project"
MERGES = [["c", "h"], ["s", "ch"], ["s", "t"], ["s", "p"], ["p", "f"], ["n", "g"], ["q", "u"],
          ["a", "u"], ["e", "i"], ["e", "u"], ["ä", "u"]]
_DOUBLE = re.compile(r"([bdfgklmnprstz])\1")
_H = re.compile(r"([aeiouäöü])h(?=[bcdfgjklmnpqrstvwxz]|$)")
_VV = re.compile(r"aa|ee|oo")
_KEEP: set | None = None
N_KEEP = 200


def keep_words() -> set:
    """The N_KEEP most frequent German words (general frequency list): left as they are spelled."""
    global _KEEP
    if _KEEP is None:
        ws = []
        f = f"{ROOT}/data/ext/freq/de_full.txt"
        if os.path.exists(f):
            for ln in open(f, encoding="utf-8"):
                p = ln.split()
                if len(p) == 2:
                    w = p[0].lower().replace("ß", "ss")
                    if w.isalpha() and w not in ws:
                        ws.append(w)
                        if len(ws) >= N_KEEP:
                            break
        _KEEP = set(ws)
    return _KEEP


# ---------------------------------------------------------------- written-form schemes
# r1 is the scheme above (silent letters).  The others go further, as hypotheses about what the script shows:
#   r2  r1, then every run of vowels becomes ONE vowel symbol (the script shows a vowel by the position or shape of the
#       next consonant, or not at all; which vowel it is, the lexicon and the language model decide)
#   r3  consonant skeleton: r1, then vowels dropped; a vowel run at the start of a word stays as the vowel symbol
#   r4  r2 after removing one inflection ending where the rest is itself a word ("probleme" and "problem" share a key)
# The vowel symbol is the letter "e": no new output symbol is needed, a recogniser pre-trained on spelling keeps its
# output layer, and every tool that expects lower-case letters keeps working.  Same definitions as
# data/agents/_shared/schemes.py (studies of 24/25 Dec 2026), which writes the vowel symbol as "V".
#
# Further schemes can be defined outside this file, in config/schemes.json:
#   {"NAME": {"module": "path/to/file.py", "call": "function", "kwargs": {...}, "strip": "characters to remove"}}
# NAME's key of a word is function(word, **kwargs) with the listed characters removed; it has to consist of the letters
# a-z ä ö ü.  The function decides everything itself (also which frequent words keep their spelling).  This is how a
# rule-based form from the textbooks, or a form learned from alignments, is tried without touching this file.
# "r0" is the spelling itself (for controls).
SCHEMES = ("r1", "r2", "r3", "r4")
VOWEL = "e"
_SCHEME = "r1"
_EXT: dict = {}
_VRUN = re.compile(r"[aeiouäöü]+")
_END = ("en", "em", "er", "es", "e", "n", "s")
_FORMS: set | None = None


def _external(name: str):
    """word -> key for a scheme of config/schemes.json (loaded once, results cached)."""
    fn = _EXT.get(name)
    if fn is None:
        import functools
        import importlib.util
        import json
        cfg = {}
        if os.path.exists(f"{ROOT}/config/schemes.json"):
            cfg = json.load(open(f"{ROOT}/config/schemes.json", encoding="utf-8"))
        if name not in cfg:
            raise ValueError(f"unknown written-form scheme {name!r}; known: {SCHEMES + ('r0',)} and {sorted(cfg)} of config/schemes.json")
        c = cfg[name]
        path = c["module"] if os.path.isabs(c["module"]) else f"{ROOT}/{c['module']}"
        spec = importlib.util.spec_from_file_location(f"_scheme_{name}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        call, kw = getattr(mod, c["call"]), c.get("kwargs") or {}
        drop = str.maketrans(c.get("map") or {}) | str.maketrans("", "", c.get("strip") or "")

        @functools.lru_cache(maxsize=None)
        def fn(w, _call=call, _kw=kw, _drop=drop):
            k = _call(w, **_kw).translate(_drop)
            if not k or not _RUN.fullmatch(k):
                raise ValueError(f"scheme {name}: key {k!r} of {w!r} is not a run of the letters a-z ä ö ü")
            return k
        _EXT[name] = fn
    return fn


def set_scheme(name) -> None:
    """Choose the written-form scheme for reduce_word (True / None = r1, the original sign-level targets)."""
    global _SCHEME
    name = "r1" if name in (True, None, "", False) else str(name)
    if name not in SCHEMES and name != "r0":
        _external(name)                          # raises if it is not defined
    _SCHEME = name


def scheme() -> str:
    return _SCHEME


def _forms() -> set:
    """Word forms of the general frequency list (first 300,000 lines): does a stem exist on its own?"""
    global _FORMS
    if _FORMS is None:
        _FORMS = set()
        f = f"{ROOT}/data/ext/freq/de_full.txt"
        if os.path.exists(f):
            with open(f, encoding="utf-8") as fh:
                for k, ln in enumerate(fh):
                    if k >= 300000:
                        break
                    p = ln.split()
                    if p:
                        _FORMS.add(p[0].lower().replace("ß", "ss"))
    return _FORMS


def _strip_ending(w: str) -> str:
    for e in _END:
        if w.endswith(e) and len(w) - len(e) >= 3 and w[: len(w) - len(e)] in _forms():
            return w[: len(w) - len(e)]
    return w


def _r1(w: str) -> str:
    s = w.replace("ck", "k").replace("tz", "z").replace("dt", "t").replace("ph", "f").replace("th", "t")
    s = _DOUBLE.sub(r"\1", s)
    s = s.replace("ie", "i")
    s = _H.sub(r"\1", s)
    s = _VV.sub(lambda m: m.group()[0], s)
    return s


def reduce_word(w: str, scheme: str | None = None) -> str:
    """w: a run of lower-case letters (ß already written ss).  The key of the word in the current scheme, or in the
    scheme named."""
    sc = scheme or _SCHEME
    if sc == "r0":
        return w
    if sc not in SCHEMES:
        return _external(sc)(w)
    if len(w) <= 2 or w in keep_words():
        return w
    if sc == "r1":
        return _r1(w)
    if sc == "r2":
        return _VRUN.sub(VOWEL, _r1(w))
    if sc == "r4":
        st = _strip_ending(w)
        return _VRUN.sub(VOWEL, st if len(st) <= 2 or st in keep_words() else _r1(st))
    s = _r1(w)                                   # r3
    m = _VRUN.match(s)
    return (VOWEL if m else "") + _VRUN.sub("", s[m.end():] if m else s)


_RUN = re.compile(r"[a-zäöü]+")


def reduce_text(text: str, scheme: str | None = None) -> str:
    """Normalised text with every word replaced by its key (current scheme, or the scheme named)."""
    return _RUN.sub(lambda m: reduce_word(m.group(), scheme), text)


class Members:
    """Language model and lexicon seen through the keys.

    logp(key, ctx): probability that the next written form is `key` = sum over the words that share
    it, with the context keys replaced by their likeliest word.  expand(text): the likeliest words
    for a decoded sequence of keys (beam over the members with the word language model)."""

    def __init__(self, lm, words):
        self.lm = lm
        self.members = {}
        for w in words:
            self.members.setdefault(reduce_word(w) if _RUN.fullmatch(w) else w, []).append(w)
        self.rep = {k: max(v, key=lambda w: lm.logp(w, ())) for k, v in self.members.items() if len(v) > 1 or v[0] != k}
        self.cache = {}

    def keys(self):
        return set(self.members)

    def logp(self, key, ctx=()):
        ck = (key, tuple(ctx[-2:]))
        v = self.cache.get(ck)
        if v is None:
            import math
            c2 = tuple(self.rep.get(c, c) for c in ctx[-2:])
            ms = self.members.get(key)
            if not ms:
                v = self.lm.logp(key, c2)
            elif len(ms) == 1:
                v = self.lm.logp(ms[0], c2)
            else:
                v = math.log(sum(math.exp(self.lm.logp(w, c2)) for w in ms))
            if len(self.cache) < 2_000_000:
                self.cache[ck] = v
        return v

    def expand(self, text: str, ctx=("<s>", "<s>"), width=4) -> str:
        toks = re.findall(r"[a-zäöü]+|[^a-zäöü\s]|\s+", text)
        beams = [(0.0, tuple(self.rep.get(c, c) for c in ctx), [])]
        for t in toks:
            if t.isspace():
                beams = [(s, c, o + [t]) for s, c, o in beams]
                continue
            cands = self.members.get(t, [t]) if _RUN.fullmatch(t) else [t]
            nb = []
            for s, c, o in beams:
                for w in cands:
                    nb.append((s + self.lm.logp(w, c), (c[-1], w), o + [w]))
            nb.sort(key=lambda b: -b[0])
            beams = nb[:width]
        return "".join(beams[0][2])
