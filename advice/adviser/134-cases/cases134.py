"""Read Bernays's case lists. The solver receives no reference polarities."""

from functools import cache
from itertools import permutations, product

import numpy as np

BIT = (0, 1)
# Forms are (operator, outer bar, middle bar). The outer letter is
# always A on the first premise and B on the second.
FORMS = tuple(product("v+", BIT, BIT))
TYPES = tuple(product(BIT, repeat=3))  # A, B, M


def truth(form, side, obj):
    op, outer, middle = form
    x, m = obj[side] ^ outer, obj[2] ^ middle
    if op == "v":
        return x or m
    if op == "+":
        return x and m
    raise ValueError(op)


def satisfies(form, side, world):
    quantifier = all if form[0] == "v" else any
    return quantifier(truth(form, side, obj) for obj in world)


@cache
def consequences(pair):
    """Project each satisfying world onto its four A,B cells."""
    possible = set()
    for inhabited in range(1, 1 << len(TYPES)):
        world = [obj for i, obj in enumerate(TYPES) if inhabited & (1 << i)]
        if all(satisfies(f, side, world) for side, f in enumerate(pair)):
            possible.add(frozenset(obj[:2] for obj in world))
    if not possible:
        raise ValueError("contradiction")
    return frozenset(
        (cell, value)
        for cell in product(BIT, repeat=2)
        for value in BIT
        if all((cell in occ) == value for occ in possible)
    )


def survivors(a, b):
    return frozenset(p for p in product(a, b) if consequences(p))


def row_choices():
    for x, m, n in product(BIT, repeat=3):
        yield (("v", x, m), ("v", x, 1 - m), ("+", x, n), ("+", x, 1 - n))


def invert_middle(pair):
    return tuple((op, x, 1 - m) for op, x, m in pair)


def bits(forms):
    return tuple(b for f in forms for b in f[1:])


def options():
    """Enumerate 47.16–17 with 48.02–03. Preserve layout order."""
    rows = list(row_choices())
    vv = sorted(survivors(FORMS[:4], FORMS[:4]))
    vp = sorted(survivors(FORMS[:4], FORMS[4:]))
    stages = {k: [] for k in ("local", "product", "six", "swap", "M")}
    for a, b in product(rows, repeat=2):
        good = survivors(a, b)
        prefix = bits(a + b)
        for i, j, k in product(vv, vp, vp):
            item = prefix + bits(i + j + k)
            stages["local"].append(item)
            shown = {i, j, k}
            if not shown <= good:
                continue
            stages["product"].append(item)
            if len(good) != 6:
                continue
            stages["six"].append(item)
            if shown | {(y, x) for x, y in shown} != good:
                continue
            stages["swap"].append(item)
            if invert_middle(j) == k:
                stages["M"].append(item)
    return {
        key: np.array(sorted(values), dtype=np.int8) for key, values in stages.items()
    }


FOUR = np.array(
    sorted(
        tuple(b for pair in order for b in pair)
        for order in permutations(product(BIT, repeat=2))
    ),
    dtype=np.int8,
)


def best(choices, scores):
    """Sorted binary rows give deterministic display choices on ties."""
    key = choices @ scores
    return choices[key == key.max()]


def read(choices, scores):
    if len(scores) != 44:
        raise ValueError("expected 44 terms")
    groups = [
        best(FOUR, scores[:8]),
        best(FOUR, scores[8:16]),
        best(choices, scores[16:]),
    ]
    return np.concatenate([g[0] for g in groups]), tuple(len(g) for g in groups)


def masked(choices, scores):
    """Suppress one display score at a time. Every other score stays noisy."""
    out = []
    for idx in range(16, 28):
        evidence = scores[16:].copy()
        evidence[idx] = 0
        col = best(choices, evidence)[:, idx]
        out.append(int(col[0]) if col.min() == col.max() else -1)
    return np.array(out)
