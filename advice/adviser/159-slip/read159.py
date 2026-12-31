"""Use handwritten examples from the definitions to compare explanations."""

import sys
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np

import lists159 as l

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "157-fractions"))
import digits157 as digits

ROWS = range(4)
METHODS = ("ink", "increasing", "proof", "ordered proof", "position", "set")
SHIFTS = tuple(product(range(-2, 3), repeat=2))
SLICES = tuple(
    slice(int(start), int(end))
    for start, end in zip(
        np.cumsum((0,) + l.LENGTHS[:-1]), np.cumsum(l.LENGTHS), strict=True
    )
)


def mask():
    return digits.l.a.masks([35])[35]


def boxes():
    marks = [
        tuple(map(int, x.split()))
        for x in (HERE / "indices.tsv").read_text().splitlines()
    ]
    if [m[0] for m in marks] != [11, 12, 13, 14] + [15] * 6 + [16] + [
        19 + i for i in ROWS for _ in range(l.LENGTHS[i])
    ]:
        raise ValueError("expected 11 source and 14 target boxes")
    return tuple(x[1:] for x in marks)


def scores(im, keep=False, shift=(0, 0)):
    features = np.stack([digits.feature(im, b, shift, keep) for b in boxes()])
    return features[11:] @ features[:11].T


def swapped(s):
    copy = s.copy()
    copy[:, [5, 8]] = s[:, [8, 5]]
    return copy


def hide(s, j):
    copy = s.copy()
    copy[j] = 0
    return copy


def totals(s, choices):
    indices = np.asarray(choices) - 1
    return s[np.arange(len(s)), indices].sum(axis=1)


def proposals(s, mode):
    """Rank full-page candidates for at most one exceptional row."""
    if mode not in ("position", "set"):
        raise ValueError(mode)
    default = tuple(l.support(i) for i in ROWS)
    options = [(0.0, default)]
    for i, b in enumerate(SLICES):
        pool = l.menu(i, mode)
        fits = totals(s[b], pool)
        baseline = fits[pool.index(default[i])]
        for xs, v in zip(pool, fits, strict=True):
            if xs != default[i]:
                options.append(
                    (float(v - baseline), default[:i] + (xs,) + default[i + 1 :])
                )
    # Prefer no change at zero gain. Other ties by row then lexical order.
    return sorted(options, key=lambda item: -item[0])


def winners(s, mode):
    rank = proposals(s, mode)
    return tuple(page for g, page in rank if g >= rank[0][0] - 1e-10)


def flags(s, mode):
    base = tuple(l.support(i) for i in ROWS)
    rank = proposals(s, mode)
    return [max(g for g, page in rank if page[i] != base[i]) for i in ROWS]


def predict(s, mode):
    if mode == "ink":
        return tuple(tuple(map(int, s[b].argmax(axis=1) + 1)) for b in SLICES)
    if mode in ("position", "set"):
        return proposals(s, mode)[0][1]
    out = []
    for i, b in enumerate(SLICES):
        pool = l.menu(i, mode)
        out.append(pool[totals(s[b], pool).argmax()])
    return tuple(out)


def grade(xs, key):
    n = sum(
        a == b
        for row, truth in zip(xs, key, strict=True)
        for a, b in zip(row, truth, strict=True)
    )
    return (
        n,
        sum(a == b for a, b in zip(xs, key, strict=True)),
        sum(l.derive(i, row) for i, row in enumerate(xs)),
    )


def detail(s, key):
    for mode in METHODS:
        xs = predict(s, mode)
        print(mode, xs, grade(xs, key))
    for mode in ("position", "set"):
        opts = proposals(s, mode)
        print(
            mode,
            len(opts),
            "row gains",
            np.round(flags(s, mode), 4),
            "ties",
            sum(g > opts[0][0] - 1e-10 for g, _ in opts),
        )
    print("last of 20 similarities", np.round(s[8], 4))


def study(im):
    key = l.reference()
    for keep in (False, True):
        print("keep aspect", keep)
        matrix = scores(im, keep)
        detail(matrix, key)
        for title, s in (
            ("swap 6 and 9", swapped(matrix)),
            ("hide final of 20", hide(matrix, 8)),
        ):
            print(
                title,
                "set",
                winners(s, "set"),
                "row gains",
                np.round(flags(s, "set"), 4),
            )
        samples = [scores(im, keep, shift) for shift in SHIFTS]
        print("last 9 above 6", sum(int(s[8, 8] > s[8, 5]) for s in samples))
        for mode in METHODS:
            xs = [predict(s, mode) for s in samples]
            grades = np.array([grade(page, key) for page in xs])
            print(
                mode,
                "mean",
                np.round(grades.mean(axis=0), 3),
                "range",
                grades[:, 0].min(),
                grades[:, 0].max(),
                "exact",
                xs.count(key),
                "exact by row",
                [sum(page[i] == key[i] for page in xs) for i in ROWS],
            )
        for kind, matrices in (
            ("ordinary", samples),
            ("swap", map(swapped, samples)),
            ("hide", (hide(s, 8) for s in samples)),
        ):
            choices = [winners(s, "set") for s in matrices]
            print(
                kind,
                "ties incl best",
                Counter(map(len, choices)),
                "unique exact",
                choices.count((key,)),
            )
            print(
                "row 20 endings across co-winners",
                Counter(
                    tuple(sorted({page[1][-1] for page in pages})) for pages in choices
                ),
            )
        print("steepest row gains (position, set)")
        for mode in ("position", "set"):
            print(mode, Counter(19 + int(np.argmax(flags(s, mode))) for s in samples))
        print("row 20 final nearest", Counter(1 + int(s[8].argmax()) for s in samples))


if __name__ == "__main__":
    study(mask())
