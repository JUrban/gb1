"""Find complete, flat, letter-renamed proposition signatures in Principia I.

No formula is asserted true or attributed to another author by a match.
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from functools import cache
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "75-parallels"))
import books75

OPS = {"imp": ">", "or": "|", "and": "&", "iff": "="}
PRINT = {r"\lor": "|", r"\supset": ">", r"\equiv": "=", r"\sim": "~"}
LABEL = re.compile(r"(?<![\d·])\*?([1-5]·\d+)\.?\s+\$(.*?)\$", re.S)
TOKEN = re.compile(r"\\[a-z]+|\\.|[^\s]", re.S)


def rename(tokens):
    """Single characters for operators, integers for letters in order of appearance."""
    names = {}
    return tuple(
        names.setdefault(x, len(names)) if x not in (">", "|", "&", "=", "~") else x
        for x in tokens
    )


def skeleton(signature):
    return tuple(0 if isinstance(x, int) else x for x in signature)


def infix(t):
    k = t[0]
    if k == "var":
        yield t[1]
    elif k == "not":
        yield "~"
        yield from infix(t[1])
    else:
        yield from infix(t[1])
        yield OPS[k]
        yield from infix(t[2])


@cache
def fingerprint(t):
    return rename(infix(t))


def display(formula):
    """Read the symbols before any proof references. Do not infer dot binding."""
    if r"\vdash" not in formula:
        return None
    body = re.split(r"\\q?quad|\\\\", formula.split(r"\vdash", 1)[1])[0]
    out = []
    for part in TOKEN.findall(body):
        if part in (
            r"\{",
            r"\}",
            "{",
            "}",
            ".",
            ":",
            "(",
            ")",
            r"\)",
            r"\,",
            r"\ldotp",
            r"\colon",
            "&",
        ):
            continue
        if part not in PRINT and part not in {"p", "q", "r", "s", "t"}:
            raise ValueError((part, body))
        new = PRINT.get(part, part)
        if out and out[-1].isalpha() and (new.isalpha() or new == "~"):
            out.append("&")
        out.append(new)
    if not re.fullmatch(r"~*[p-t](?:[>&|=]~*[p-t])*", "".join(out)):
        raise ValueError(body)
    return rename(out)


def catalog(folder):
    raw = books75.read(folder, "Principia")
    out = defaultdict(list)
    for page, text in books75.sections("Principia", raw, inspect=True):
        if not 94 <= int(page[2:]) <= 131:
            continue
        for label, formula in LABEL.findall(text):
            sig = display(formula)
            if sig:
                out[sig].append((int(page[2:]), label, " ".join(formula.split())))
    return dict(out)


def labels(entries):
    return sorted({label for page, label, formula in entries})
