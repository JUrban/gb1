"""Select one 4 using only the old formula labels. See plan.md."""

import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "176-shape"))
import read176 as m

a, s, t = m.a, m.s, m.t
N = len(t.SHIFTS)
TOL = 1e-10


class Queries(NamedTuple):
    marks: list
    samples: list


class Pool(NamedTuple):
    names: list
    fours: list
    endings: dict
    banks: list


def inputs():
    marks, photos, samples, banks = m.inputs()
    fit = [
        i
        for i, r in enumerate(marks)
        if r.name != "end" and not r.name.startswith("text")
    ]
    seen = {photos[marks[i].page] for i in fit}
    text = [
        i
        for i, r in enumerate(marks)
        if r.name.startswith("text") and photos[r.page] not in seen
    ]
    held = {photos[marks[i].page] for i in text}
    formula = {photos[p] for p in (35, 39, 40)}
    if (len(fit), len(seen), len(text), len(held)) != (12, 5, 18, 13) or (
        seen | held
    ) & formula:
        raise ValueError("recheck selection and evaluation photographs")
    ends = {
        d: [
            samples[N * i + t.CENTER]
            for i, r in enumerate(marks)
            if r.name == "end"
            and r.page not in t.FLAGGED
            and r.digit == d
            and photos[r.page] not in seen | held | formula
        ]
        for d in (2, 8)
    }
    if [len(ends[d]) for d in (2, 8)] != [6, 4]:
        raise ValueError("recheck page endings")
    # Study 175 stores page 40 before page 39. Restore page order for ties.
    den = [r for r in a.inventory() if r.page in (39, 40)]
    indices = sorted(
        [i for i, r in enumerate(den) if r.digit == 4], key=lambda i: den[i].page
    )
    names = ["35"] + [
        f"40.{den[i].name}" if den[i].page == 40 else den[i].name for i in indices
    ]
    fours = [banks[0][0][1]] + [banks[1][0][i] for i in indices]
    if (
        len(set(names)) != 10
        or banks[0][1][1] != 4
        or any(banks[1][1][i] != 4 for i in indices)
    ):
        raise ValueError("recheck reference inventory")

    def subset(ix):
        return Queries(
            [marks[i] for i in ix],
            [x for i in ix for x in samples[i * N : (i + 1) * N]],
        )

    return subset(fit), subset(text), photos, Pool(names, fours, ends, banks)


def read(queries, pool):
    """Return bank × mark × placement × candidate × (right, wrong, skip, call 4)."""
    masks = queries.samples
    geometry = np.stack([s.measurements(x) for x in masks])
    labels = np.repeat([r.digit for r in queries.marks], N)
    four = a.scores(masks, pool.fours)
    result = []
    for refs, digits in pool.banks:
        weights, values = {}, {}
        for d in (2, 8):
            ends = pool.endings[d]
            options = ends + [refs[i] for i in np.flatnonzero(digits == d)]
            v = np.stack([s.measurements(x) for x in options])
            weights[d] = s.weights(geometry, v[: len(ends)], v[len(ends) :])[-1]
            values[d] = a.scores(masks, options)
        rows = []
        for i in range(len(queries.marks)):
            ix = slice(N * i, N * (i + 1))
            calls = s.winners([values[2][:, ix], four[:, ix], values[8][:, ix]])

            # Retain the 4 axis. Integrate independent choices for 2 and 8.
            def mean(event, left=weights[2][ix], right=weights[8][ix]):
                return np.einsum(
                    "qi,qijk,qk->qj",
                    left,
                    event,
                    right,
                    optimize=True,
                )

            right = mean(calls == labels[ix, None, None, None])
            skip = mean(calls == 0)
            rows.append(
                np.stack([right, 1 - right - skip, skip, mean(calls == 4)], axis=-1)
            )
        result.append(np.stack(rows))
    return np.stack(result)


def rates(marks, photos, table, drop=None):
    """Mean call probabilities by photograph on calibration marks at center."""
    p = table[:, :, t.CENTER, :, 3].mean(axis=0)
    rates = []
    for d in (4, 2):
        groups = {}
        for r, v in zip(marks, p, strict=True):
            if r.digit == d and photos[r.page] != drop:
                groups.setdefault(photos[r.page], []).append(v)
        if not groups:
            raise ValueError("missing calibration class")
        rates.append(np.mean([np.mean(g, axis=0) for g in groups.values()], axis=0))
    return np.stack(rates)


def choose(rates, pool):
    hit, false = rates[:, pool]
    diff = hit - false
    tied = diff >= diff.max() - TOL
    tied &= false <= false[tied].min() + TOL
    return pool[np.flatnonzero(tied)[0]]


def totals(marks, x):
    """Sum expected counts by mark. Keep candidates separate."""
    four = np.array([r.digit == 4 for r in marks])
    return np.column_stack((x[four, :, :3].sum(0), x[~four].sum(0)))


def report(train, test, photos, pool):
    fit = read(train, pool)
    p = rates(train.marks, photos, fit)
    options = [np.arange(10), np.arange(1, 10)]
    wins = [choose(p, ix) for ix in options]
    print("selected", *(pool.names[i] for i in wins))
    for page in sorted({r.page for r in train.marks}):
        q = rates(train.marks, photos, fit, drop=photos[page])
        print("omit", page, *(pool.names[choose(q, ix)] for ix in options))
    result = read(test, pool)
    center = result[:, :, t.CENTER]
    full = totals(test.marks, center.mean(0))
    print(
        "candidate, calibration hit / false, text 4 right wrong skip, other right wrong skip false"
    )
    for name, rates_i, v in zip(pool.names, p.T, full, strict=True):
        print(name, rates_i.round(4), v.round(4))
    for name, x in zip(
        ("equal", "subscripts", "denominators", "shift mean"),
        (center.mean(0), *center, result.mean(axis=(0, 2))),
        strict=True,
    ):
        print(name)
        table = totals(test.marks, x)
        for ix, k in zip(options, wins, strict=True):
            print(
                pool.names[k], table[k].round(4), "uniform", table[ix].mean(0).round(4)
            )


if __name__ == "__main__":
    report(*inputs())
