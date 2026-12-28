"""What could be copied from the displayed text? No keys or answers needed."""

import re
from dataclasses import dataclass

ROW = re.compile(r"    l(\d+): (.*)")
GAP = re.compile(r"⟦(\d+)⟧")
MATH = re.compile(r"\$[^$\n]*\$")
PLAIN = re.compile(r"[^\W\d_]+[.,;:]?")
TOKEN = re.compile(r"\$[^$\n]*\$|⟦\d+⟧|[^\s$⟦]+")


def eligible_empty(text, mark):
    parts = text.split()
    if parts.count(mark) != 1:
        return False
    i = parts.index(mark)
    return (
        len(parts) >= 7
        and 2 <= i <= len(parts) - 3
        and all(PLAIN.fullmatch(t) for j, t in enumerate(parts) if j != i)
    )


def sections(text):
    """Each non-header section includes all its supplied context rows."""
    current = None
    groups = {}
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            if current in groups:
                raise ValueError("duplicate heading")
            groups[current] = []
        elif m := ROW.fullmatch(line):
            if current is None or m[2].count("$") % 2:
                raise ValueError("row format")
            groups[current].append((int(m[1]), m[2]))
    return groups


def shown(formula):
    return all(c not in formula for c in "◌¤⟦⟨")


@dataclass(frozen=True)
class View:
    page: int
    row: int
    left: tuple
    right: tuple
    closest: str | None
    empty_shape: bool


def views(pages):
    """Previous and next are first in their respective lists, ties go left."""
    out = {}
    for name, rows in sections(pages).items():
        page = int(name.removeprefix("Page "))
        formulas = []
        gaps = []
        pos = 0
        for row, text in rows:
            for tok in TOKEN.findall(text):
                if m := GAP.fullmatch(tok):
                    gaps.append((int(m[1]), row, pos, eligible_empty(text, tok)))
                elif MATH.fullmatch(tok) and shown(tok):
                    formulas.append((pos, tok))
                pos += 1
        for n, row, index, empty in gaps:
            if n in out:
                raise ValueError("two copies of a question")
            left = tuple(f for j, f in reversed(formulas) if j < index)
            right = tuple(f for j, f in formulas if j > index)
            nearest = min(
                formulas, key=lambda item: abs(item[0] - index), default=(0, None)
            )[1]
            out[n] = View(page, row, left, right, nearest, empty)
    if len(out) != len(GAP.findall(pages)):
        raise ValueError("missing numbered place")
    return out


def inventory(text):
    return tuple(
        f
        for rows in sections(text).values()
        for _, line in rows
        for f in MATH.findall(line)
        if shown(f)
    )


def ink_prompts(text):
    result = {}
    for name, rows in sections(text).items():
        if sum(line.count("¤") for _, line in rows) != 1:
            raise ValueError("expected a single question mark")
        result[name] = tuple(
            f for _, line in rows for f in MATH.findall(line) if shown(f)
        )
    return result
