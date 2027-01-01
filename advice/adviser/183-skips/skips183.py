"""Cross the 4s from 177 with the denominator 2s from 180. See plan.md."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "180-bend"))
import bend180 as b

c, m = b.c, b.f.m
TOL = 1e-10
METHODS = ("uniform", "fewest skips", "most correct")


def read(queries, pool, twos):
    """Mark × shift × four × two × (right, wrong, skip). Average the draws of 8."""
    masks = queries.samples
    labels = np.repeat([r.digit for r in queries.marks], c.N)[:, None, None, None]
    two = c.a.scores(masks, twos)
    four = c.a.scores(masks, pool.fours)
    size = np.stack([c.s.measurements(x) for x in masks])
    ends = pool.endings[8]
    results = []
    for refs, digits in pool.banks:
        options = ends + [refs[i] for i in np.flatnonzero(digits == 8)]
        v = np.stack([c.s.measurements(x) for x in options])
        weights = c.s.weights(size, v[: len(ends)], v[len(ends) :])[-1]
        calls = c.s.winners([two, four, c.a.scores(masks, options)])
        events = (calls == labels, (calls != labels) & (calls != 0), calls == 0)
        results.append(
            np.stack([np.einsum("qtfe,qe->qft", x, weights) for x in events], axis=-1)
        )
    return np.mean(results, axis=0).reshape(
        len(queries.marks), c.N, len(pool.fours), len(twos), 3
    )


def calibration(marks, photos, rates, drop47=False):
    by_photo = {}
    for r, x in zip(marks, rates, strict=True):
        if r.digit == 4 and not (drop47 and r.page == 47):
            by_photo.setdefault(photos[r.page], []).append(x[m.CENTER])
    if len(by_photo) != 3 - int(drop47):
        raise ValueError("recheck calibration photographs")
    return np.mean([np.mean(g, axis=0) for g in by_photo.values()], axis=0)


def choices(fit):
    """Uniform tie handling avoids importing a preference from the inventory."""
    skip = fit[..., 2]
    right = fit[..., 0]
    masks = np.stack(
        [
            np.ones_like(skip, dtype=bool),
            skip <= skip.min(-1, keepdims=True) + TOL,
            right >= right.max(-1, keepdims=True) - TOL,
        ]
    )
    return masks / masks.sum(-1, keepdims=True)


def targets(marks, rates):
    idx = m.groups(marks)
    groups = {
        "4": idx["four"],
        "101": [i for i in idx["four"] if marks[i].page == 101],
        "rest": [i for i in idx["four"] if marks[i].page != 101],
        "list": idx["list"],
    }
    if [len(g) for g in groups.values()] != [8, 2, 6, 8]:
        raise ValueError("recheck test groups")
    return {name: rates[ids].mean(0) for name, ids in groups.items()}


def pairs(fit, test):
    """Per fixed 4 count successes, reversals, outcome ties and calibration ties."""
    i, j = np.triu_indices(fit.shape[1], 1)
    x = fit[:, i, 2] - fit[:, j, 2]
    y = test[:, i, 1] - test[:, j, 1]
    rated = abs(x) > TOL
    strict = rated & (abs(y) > TOL)
    cases = [strict & (x * y > 0), strict & (x * y < 0), rated & ~strict, ~rated]
    return np.stack([col.sum(1) for col in cases], axis=1)


def apply(weights, test):
    """Method × fixed 4 × outcome, in percent."""
    return 100 * np.einsum("mft,ftk->mfk", weights, test)


def report(names, refs, fit, groups):
    primary = np.array(names) != "40.p2"
    weights = choices(fit)
    print(
        "4, choices minimizing skips, pair counts (win, loss, outcome tie, calibration tie), wrong on 4s by method"
    )
    counts = pairs(fit, groups["4"][m.CENTER])
    errors = apply(weights, groups["4"][m.CENTER])[..., 1]
    for j, name in enumerate(names):
        print(
            name,
            ",".join(np.array(refs)[weights[1, j] > 0]),
            counts[j],
            errors[:, j].round(3),
        )
    for key, x in groups.items():
        y = x[m.CENTER]
        print(key, "pairs", pairs(fit, y)[primary].sum(0))
        print(key, "primary center", apply(weights, y)[:, primary].mean(1).round(4))
        print(
            key,
            "primary shifts",
            apply(weights, x.mean(0))[:, primary].mean(1).round(4),
        )
        print(key, "40.p2 center", apply(weights, y)[:, ~primary].mean(1).round(4))


if __name__ == "__main__":
    train, text, photos, pool = c.inputs()
    refs = b.references(pool)
    old = read(train, pool, list(refs.values()))
    fits = [calibration(train.marks, photos, old, drop) for drop in (False, True)]
    groups = targets(text.marks, read(text, pool, list(refs.values())))
    print("Row order", METHODS, "columns right wrong skip %")
    for condition, fit in zip(("all", "without 47"), fits, strict=True):
        print(condition)
        report(pool.names, list(refs), fit, groups)
    print("without p17")
    keep = np.array(list(refs)) != "p17"
    report(
        pool.names,
        np.array(list(refs))[keep],
        fits[0][:, keep],
        {k: v[:, :, keep] for k, v in groups.items()},
    )
