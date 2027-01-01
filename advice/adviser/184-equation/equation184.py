"""Use the two factor boxes on page 47 to choose a pair of handwriting examples."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "183-skips"))
import skips183 as s

c = s.c
CENTER = s.m.CENTER
RULES = ("uniform", "equation", "individual", "first", "second", "keep4", "keep2")


def factors(train):
    """Return both sets of crops in reading order, without the digit labels."""
    boxes = [
        (r.name, train.samples[i * c.N : (i + 1) * c.N])
        for i, r in enumerate(train.marks)
        if r.page == 47
    ]
    if [k for k, _ in boxes] != ["03a", "03b"]:
        raise ValueError("check the factor locations on 47.03")
    return boxes[0][1], boxes[1][1]


def credit(a, b):
    first = (a == 4).astype(float)
    second = (b == 4).astype(float)
    return np.stack([a * b**3 == 256, (first + second) / 2, first, second], axis=-1)


def scores(images, pool, twos):
    """Shift × four × two × criterion. Share the actual 8 within each draw."""
    masks = [*images[0], *images[1]]
    two = c.a.scores(masks, twos)
    four = c.a.scores(masks, pool.fours)
    geo = np.array([[c.s.measurements(x) for x in row] for row in images])
    ends = pool.endings[8]
    sources = []
    for refs, digits in pool.banks:
        options = ends + [refs[i] for i in np.flatnonzero(digits == 8)]
        opt = np.stack([c.s.measurements(x) for x in options])
        # The mean squared distance differs from distance to the midpoint
        # by a term independent of the 8. This preserves ties as well.
        w = c.s.weights(geo.mean(0), opt[: len(ends)], opt[len(ends) :])[-1]
        calls = c.s.winners([two, four, c.a.scores(masks, options)])
        a, b = np.split(calls, 2)
        sources.append(np.einsum("qtfer,qe->qftr", credit(a, b), w))
    return np.mean(sources, axis=0)


def choices(x):
    """Rule × four × two, uniform among tied pairs for each criterion."""
    best = x >= x.max(axis=(0, 1), keepdims=True) - s.TOL
    dist = np.moveaxis(best / best.sum((0, 1), keepdims=True), -1, 0)
    uniform = np.full_like(dist[0], 1 / dist[0].size)
    keep4 = dist[0].sum(1, keepdims=True) * uniform.shape[0] * uniform
    keep2 = dist[0].sum(0, keepdims=True) * uniform.shape[1] * uniform
    return np.stack([uniform, *dist, keep4, keep2])


def report(names, refs, values, groups):
    center = choices(values[CENTER])
    for label, x in (("center", values[CENTER]), ("mean selection", values.mean(0))):
        weights = choices(x)
        print(label, "best scores", x.max((0, 1)).round(6))
        for rule, w in zip(RULES[1:5], weights[1:5], strict=True):
            print(
                rule,
                "winners",
                int((w > 0).sum()),
                " ".join(
                    f"{names[i]}/{refs[j]}" for i, j in zip(*np.nonzero(w), strict=True)
                ),
            )
        for group, table in groups.items():
            rates = 100 * np.einsum("mft,qftk->mqk", weights, table)
            print(group, "center outcomes and mean shifted accuracy (%)")
            for rule, v in zip(RULES, rates, strict=True):
                print(rule, *v[CENTER].round(4), round(v[:, 0].mean(), 4))
            hits = 100 * table[CENTER, :, :, 0][weights[1] > 0]
            print("equation range", round(hits.min(), 4), round(hits.max(), 4))
    changed = [np.count_nonzero(choices(x)[1] != center[1]) > 0 for x in values]
    print("Changed equation winners", sum(changed), "of", len(values))


if __name__ == "__main__":
    train, text, _, pool = c.inputs()
    refs = s.b.references(pool)
    twos = list(refs.values())
    values = scores(factors(train), pool, twos)
    groups = s.targets(text.marks, s.read(text, pool, twos))
    report(pool.names, list(refs), values, groups)
