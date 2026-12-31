"""All irredundant readings of the visible skeleton. Values in eighths."""

from collections import Counter
from itertools import permutations, product

import numpy as np

FIXED = ((0, 8), (0, 8, 4), (4, 8))
Z, U, B, E, V = (0, None, None), (None, None), (None, 8, None), (None, 8), (None,) * 3
LAYOUT = (Z, U, B, E, Z, U, V, U, V, U, B, E)


def chains(i, n=8):
    """Starting at i, list successively smaller reachable thresholds."""
    for bits in range(1 << (n - i - 1)):
        heads = [q for q in range(n, i + 1, -1) if bits >> (q - i - 2) & 1]
        heads.append(i + 1)
        # Each second premise must first become available on the previous step.
        menus = [
            range(heads[j - 1], heads[j - 2] if j >= 2 else n + 1)
            for j in range(1, len(heads))
        ]
        for ps in product(*menus):
            yield ((i, heads[0]),) + tuple(
                (i, p, q) for p, q in zip(ps, heads[1:], strict=True)
            )


def shape(rule):
    return tuple(v if v in (0, 8) else None for v in rule)


def groups(minima, forms):
    """Fit unordered chains to a multiset of printed rule shapes."""
    menus = []
    for i in minima:
        fixed = {r for r in FIXED if r[0] == i}
        choices = []
        for chain in chains(i):
            if fixed.issubset(chain):
                mobile = tuple(r for r in chain if r not in fixed)
                choices.append((mobile, Counter(map(shape, mobile))))
        menus.append(choices)

    def fit(j, needs, rules):
        if j == len(menus):
            if not needs:
                yield rules
            return
        for rs, counts in menus[j]:
            if counts <= needs:
                yield from fit(j + 1, needs - counts, rules + rs)

    yield from fit(0, Counter(forms), ())


def unordered():
    # No unknown can take the integer 0. The two zero rules can vary separately.
    return (
        list(groups([0], [Z, Z])),
        list(groups(range(7, 0, -1), [f for f in LAYOUT if f != Z])),
    )


def expand(bases, zero):
    """All placements within matching printed shapes, including premise order."""
    forms = [f for f in LAYOUT if (f == Z) == zero]
    kinds = list(dict.fromkeys(forms))
    rows = [
        [
            v
            for f in kinds
            for rule in base
            if shape(rule) == f
            for v in rule
            if v not in (0, 8)
        ]
        for base in bases
    ]
    # Compile the permutations once on column numbers instead of actual values.
    menus = []
    cols = iter(range(len(rows[0])))
    for f in kinds:
        blocks = [
            tuple(next(cols) for x in f if x is None) for _ in range(forms.count(f))
        ]
        arrangements = []
        for order in permutations(blocks):
            flips = [(r, (r[1], r[0], r[2])) if f == V else (r,) for r in order]
            arrangements.extend(product(*flips))
        menus.append(arrangements)

    picks = []
    for choice in product(*menus):
        by_form = dict(zip(kinds, map(iter, choice), strict=True))
        picks.append([c for f in forms for c in next(by_form[f])])
    slots = [
        j
        for j, f in enumerate(f for f in LAYOUT for v in f if v is None)
        if (f == Z) == zero
    ]
    values = np.asarray(rows, dtype=np.uint8)[:, np.array(picks)]
    return np.array(slots), values.reshape(-1, len(slots))


def factors():
    a, b = unordered()
    return expand(a, True), expand(b, False)


def conventional(factor):
    slots, values = factor
    keep = np.ones(len(values), dtype=bool)
    for j, slot in enumerate(slots):
        if slot < 7:
            keep &= values[:, j] % 2 == 0
        if slot in (11, 16):
            keep &= values[:, j] < values[:, j + 1]
    return slots, values[keep]


if __name__ == "__main__":
    a, b = unordered()
    print("Unordered", len(a), len(b))
    for part in (expand(a, True), expand(b, False)):
        print(part[0], part[1].shape, conventional(part)[1].shape)
