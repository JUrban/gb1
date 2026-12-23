"""Output alphabet of the recogniser.

Shorthand has no letter case, so targets are lower-cased.  A formula region is
one placeholder symbol FORMULA; formulas are transcribed separately.
"""
import re
import unicodedata

FORMULA = "¤"
BLANK = 0
CHARS = list(" abcdefghijklmnopqrstuvwxyzäöü0123456789.,:;!?()-„“§/'=+&…") + [FORMULA]
STOI = {c: i + 1 for i, c in enumerate(CHARS)}
ITOS = {i + 1: c for i, c in enumerate(CHARS)}
VOCAB = len(CHARS) + 1

_MAP = {"ß": "ss", "é": "e", "è": "e", "à": "a", "ç": "c", "–": "-", "—": "-", "’": "'", "`": "'", "\"": "“", "ſ": "s",
        "[": "(", "]": ")", "{": "(", "}": ")", "*": "", "|": "", "<": "", ">": "", "·": "."}


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFC", s).lower()
    s = "".join(_MAP.get(c, c) for c in s)
    s = "".join(c for c in s if c in STOI)
    return re.sub(r"\s+", " ", s).strip()


def encode(s: str):
    return [STOI[c] for c in normalize(s)]


def decode(ids):
    return "".join(ITOS[i] for i in ids if i != BLANK)
