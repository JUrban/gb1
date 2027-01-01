"""Use the initial digit of 256 on 47.03 as an example of 2."""

import json

import numpy as np

import equation184 as e

# Rectified half-open bounds. The component spans [811,858) x [462,514).
# Leave three pixels around it. The 5 begins at x=878.
BOX = (808, 459, 861, 517)


def result():
    t = e.c.t
    ink = t.ink
    manifest = ink.f.ROOT / "annotations/pages_manifest.json"
    (rec,) = [r for r in json.loads(manifest.read_text()) if r["page"] == 47]
    if ink.f.pages()[47] != rec["photo"]:
        raise ValueError("check photo for 47.03")
    mask = ink.ink_mask(ink.darkness(ink.from_original(rec)))
    mark = t.a.Mark(47, "03result", BOX, 2)
    return list(t.crops([mark], {47: mask}))


def match(crops, twos, allowed):
    """Uniformly split ties across the most similar eligible twos."""
    scores = e.c.a.scores(crops, twos).mean(0)
    eligible = np.where(allowed, scores, -np.inf)
    best = eligible >= eligible.max(1, keepdims=True) - e.s.TOL
    return best / best.sum(1, keepdims=True)


def compare(values, weights, picks):
    """Center the targets. Change only the placement of the new reference."""
    old = values[e.CENTER, : len(weights)]
    return weights @ old, picks @ old, values[e.CENTER, len(weights) :]


def report(train, text, pool, crops):
    refs = e.s.b.references(pool)
    twos = list(refs.values())
    fit = e.scores(e.factors(train), pool, twos)
    joint = e.choices(fit[e.CENTER])[1]
    (f,) = np.flatnonzero(joint.sum(1))
    weights = joint[f]
    if pool.names[f] != "40.p2" or np.count_nonzero(weights) != 7:
        raise ValueError("check the equation winners")
    picks = match(crops, twos, weights > 0)
    print("2, weight at center, weight summed over placements")
    for name, w, n in zip(refs, picks[e.CENTER], picks.sum(0), strict=True):
        print(name, w, n)

    # Post-hoc controls. Does screening the 2s matter for the match?
    unrestricted = match(crops, twos, np.ones(len(twos), dtype=bool))
    print("Same match over all eight", np.all(picks == unrestricted, axis=1).sum())
    # Does replacing the reference preserve the original arithmetic score?
    direct_fit = e.scores(e.factors(train), pool, crops)[e.CENTER, f, :, 0]
    print("Equation with direct 2, min max", direct_fit.min(), direct_fit.max())
    raw = e.s.read(text, pool, twos + crops)[:, :, f]
    groups = e.s.targets(text.marks, raw)
    for group, table in groups.items():
        baseline, matched, direct = compare(table, weights, picks)
        print(group, "right wrong skip (%)")
        print("uniform among winners", (100 * baseline).round(4))
        for name, rates in (("match", matched), ("direct", direct)):
            print(name, "center", (100 * rates[e.CENTER]).round(4))
            print(name, "mean", (100 * rates.mean(0)).round(4))
            print(
                name,
                "max change in points",
                round(100 * abs(rates - rates[e.CENTER]).max(), 6),
            )
    print("per mark right (%) at center, uniform among winners, match, direct")
    for r, row in zip(text.marks, raw, strict=True):
        baseline, matched, direct = compare(row, weights, picks)
        hits = np.stack([baseline, matched[e.CENTER], direct[e.CENTER]])[:, 0]
        print(r.page, r.name, r.digit, (100 * hits).round(4))


if __name__ == "__main__":
    train, text, _, pool = e.c.inputs()
    report(train, text, pool, result())
