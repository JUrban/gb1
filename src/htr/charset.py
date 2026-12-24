"""Output alphabet of the recogniser.

Shorthand has no letter case, so targets are lower-cased.  A formula region is
one placeholder symbol FORMULA; formulas are transcribed separately.

Two target schemes:

* characters (default): one CTC symbol per character;
* units: characters plus multi-character units learnt by byte-pair encoding on
  the training vocabulary (`build_units`).  A Gabelsberger outline stands for
  a whole word, frequent words are single arbitrary signs and prefixes/endings
  have signs of their own, so "der", "formel", "ung", "sch" as single symbols
  are closer to what is on the paper than letter-by-letter spelling.  The
  scheme is a property of a model: `set_units(merges)` is called when a
  checkpoint is loaded (`autoalign.load_model`) or by `train.py --units`.

Spaces, punctuation, digits and the formula placeholder are always single symbols.
"""
from __future__ import annotations

import json
import sys
import os
import re
import unicodedata
from collections import Counter

FORMULA = "¤"
BLANK = 0
CHARS = list(" abcdefghijklmnopqrstuvwxyzäöü0123456789.,:;!?()-„“§/'=+&…") + [FORMULA]
STOI = {c: i + 1 for i, c in enumerate(CHARS)}
ITOS = {i + 1: c for i, c in enumerate(CHARS)}
VOCAB = len(CHARS) + 1          # size of the character scheme; use vocab_size() for the current scheme
LETTER_RUN = re.compile(r"[a-zäöü]+")

_MERGES: list = []              # BPE merges in order, [[a, b], ...]
_SIGNS = False                  # sign-level targets (htr/signs.py): words are reduced to what the shorthand writes;
                                # True = the original scheme (r1), or the name of another written-form scheme ("r2", ...)
_RANK: dict = {}
_CACHE: dict = {}

_MAP = {"ß": "ss", "é": "e", "è": "e", "à": "a", "ç": "c", "–": "-", "—": "-", "’": "'", "`": "'", "\"": "“", "ſ": "s",
        "[": "(", "]": ")", "{": "(", "}": ")", "*": "", "|": "", "<": "", ">": "", "·": "."}


def vocab_size() -> int:
    return len(STOI) + 1


def units() -> list:
    return [list(m) for m in _MERGES]


def signs_on():
    """False, True (scheme r1) or the name of a written-form scheme: truthy when targets are written forms."""
    return _SIGNS


def set_units(merges, signs: bool = False) -> None:
    """Switch the target scheme: `merges` is a list of BPE merges ([a, b] pairs, in order) or None/[] for characters;
    `signs` additionally reduces every word to its sign-level key before it is encoded (htr/signs.py): True for the
    original scheme (silent letters), or the name of a written-form scheme ("r2", "r3", "r4")."""
    global _MERGES, _RANK, _SIGNS
    _SIGNS = signs if isinstance(signs, str) and signs not in ("", "r1") else bool(signs)
    if _SIGNS or "htr.signs" in sys.modules:
        import htr.signs as _sg
        _sg.set_scheme(_SIGNS)
    for k in [k for k in STOI if len(k) > 1]:
        del ITOS[STOI[k]]
        del STOI[k]
    _MERGES = [tuple(m) for m in (merges or [])]
    _RANK = {m: i for i, m in enumerate(_MERGES)}
    _CACHE.clear()
    for a, b in _MERGES:
        u = a + b
        if u not in STOI:
            i = len(STOI) + 1
            STOI[u] = i
            ITOS[i] = u


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFC", s).lower()
    s = "".join(_MAP.get(c, c) for c in s)
    s = "".join(c for c in s if c in STOI and len(c) == 1)
    return re.sub(r"\s+", " ", s).strip()


_TYPOS = None


def fix_typos(s: str) -> str:
    """Normalised text with the typing errors of the transcription corrected (annotations/typos.tsv)."""
    global _TYPOS
    if _TYPOS is None:
        _TYPOS = {}
        p = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "annotations", "typos.tsv")
        if os.path.exists(p):
            for ln in open(p, encoding="utf-8"):
                f = ln.rstrip("\n").split("\t")
                if len(f) >= 2 and not ln.startswith("#"):
                    _TYPOS[f[0]] = f[1]
    if not _TYPOS:
        return s
    return re.sub(r"[a-zäöüß]+", lambda m: _TYPOS.get(m.group(0), m.group(0)), s)


def _bpe(word: str):
    """Segment a run of letters with the current merges (standard BPE application)."""
    if not _RANK or len(word) == 1:
        return list(word)
    hit = _CACHE.get(word)
    if hit is not None:
        return hit
    parts = list(word)
    while len(parts) > 1:
        best, bi = None, -1
        for i in range(len(parts) - 1):
            r = _RANK.get((parts[i], parts[i + 1]))
            if r is not None and (best is None or r < best):
                best, bi = r, i
        if best is None:
            break
        a, b = parts[bi], parts[bi + 1]
        out, i = [], 0
        while i < len(parts):
            if i < len(parts) - 1 and parts[i] == a and parts[i + 1] == b:
                out.append(a + b); i += 2
            else:
                out.append(parts[i]); i += 1
        parts = out
    _CACHE[word] = parts
    return parts


def pieces(s: str):
    """Normalised text as a list of symbol strings."""
    s = normalize(s)
    out, pos = [], 0
    if _SIGNS:
        from htr.signs import reduce_text
        s = reduce_text(s)
    for m in LETTER_RUN.finditer(s):
        out += list(s[pos:m.start()])
        out += _bpe(m.group())
        pos = m.end()
    out += list(s[pos:])
    return out


def encode(s: str):
    return [STOI[p] for p in pieces(s)]


def encode_tokens(text: str):
    """[(token, ids)] for the space-separated tokens of normalised text (spaces themselves not included)."""
    return [(tok, encode(tok)) for tok in normalize(text).split(" ") if tok]


def decode(ids):
    return "".join(ITOS[i] for i in ids if i != BLANK)


def build_units(word_counts: dict, n_merges: int, min_count: float = 4.0):
    """Learn BPE merges from weighted word counts. Returns list of [a, b]."""
    vocab = {tuple(w): c for w, c in word_counts.items() if LETTER_RUN.fullmatch(w)}
    merges = []
    for _ in range(n_merges):
        pairs = Counter()
        for sym, c in vocab.items():
            for a, b in zip(sym, sym[1:]):
                pairs[(a, b)] += c
        if not pairs:
            break
        (a, b), cnt = max(pairs.items(), key=lambda kv: (kv[1], kv[0]))
        if cnt < min_count:
            break
        merges.append([a, b])
        new = {}
        for sym, c in vocab.items():
            out, i = [], 0
            while i < len(sym):
                if i < len(sym) - 1 and sym[i] == a and sym[i + 1] == b:
                    out.append(a + b); i += 2
                else:
                    out.append(sym[i]); i += 1
            new[tuple(out)] = new.get(tuple(out), 0) + c
        vocab = new
    return merges


def load_units(path: str):
    return json.load(open(path, encoding="utf-8"))["merges"]
