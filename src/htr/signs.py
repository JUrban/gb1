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


def reduce_word(w: str) -> str:
    """w: a run of lower-case letters (ß already written ss)."""
    if len(w) <= 2 or w in keep_words():
        return w
    s = w.replace("ck", "k").replace("tz", "z").replace("dt", "t").replace("ph", "f").replace("th", "t")
    s = _DOUBLE.sub(r"\1", s)
    s = s.replace("ie", "i")
    s = _H.sub(r"\1", s)
    s = _VV.sub(lambda m: m.group()[0], s)
    return s


_RUN = re.compile(r"[a-zäöü]+")


def reduce_text(text: str) -> str:
    """Normalised text with every word replaced by its key."""
    return _RUN.sub(lambda m: reduce_word(m.group()), text)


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
