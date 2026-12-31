"""Score the frozen choices, including every set of four available examples."""

import numpy as np

import pick181 as p


def evaluate(refs, subs, sources):
    """Score only after selection. Assert the reference crops match study 180."""
    train, text, photos, pool = p.b.c.inputs()
    old = p.b.references(pool)
    controls, weights = p.b.f.m.controls(train, photos)
    if (
        list(old) != list(refs)
        or [r.page for r in train.marks if r.digit == 2] != sources.tolist()
    ):
        raise ValueError("check reference order")
    examples = [*refs.values(), *subs]
    for x, y in zip(examples, [*old.values(), *controls], strict=True):
        np.testing.assert_array_equal(x, y)
    scores = np.stack(p.b.f.rates(text, photos, pool, examples), axis=1)
    # Exploratory comparison of using 93.11 itself versus its preferred candidate.
    (i,) = np.flatnonzero(sources == 93)
    by_mark = contrast(text, pool, subs[i], refs["p5"])
    return scores[: len(refs)], scores[len(refs) :], weights, by_mark


def contrast(text, pool, direct, selected):
    m = p.b.f.m
    calls = m.direct(text, pool, pool.names.index("40.p2"), [direct, selected]).mean(0)
    return {
        (r.page, r.name): calls[i, m.CENTER, :, :3]
        for i, r in enumerate(text.marks)
        if r.digit == 4
    }


def outcomes(picks, scores, sets):
    """Set × panel × region × placement summary × event, in percent."""
    return scores[np.stack([picks[ids] for ids in sets])]


def tally(delta):
    return (
        int((delta > 1e-10).sum()),
        int((abs(delta) <= 1e-10).sum()),
        int((delta < -1e-10).sum()),
    )


def report(refs, picks, sources, scores, controls, weights, by_mark):
    print(
        "Center: list right wrong skip false4, true4 right wrong skip | shift mean: list right, true4 right"
    )

    def row(name, x):
        print(name, x[0].round(3), x[1, [0, 4]].round(3))

    print("True 4s, direct 93.11 then position 5, right wrong skip (%)")
    for key, v in by_mark.items():
        print(*key, (100 * v[0]).round(3), (100 * v[1]).round(3))
    row("Uniform", scores.mean(0))
    row("Direct subscript", np.average(controls, axis=0, weights=weights))
    for page in (83, 93):
        row(f"Direct {page}", controls[sources == page].mean(0))
    for name, x in zip(refs, scores, strict=True):
        row(name, x)
    values = outcomes(picks, scores, p.FOURS)
    base = scores[np.array(p.FOURS)].mean(1)
    print(
        "Sets of four, uniform mean and selections, wins/ties/losses on list 2s vs uniform"
    )
    row("Uniform", base.mean(0))
    for j, panel in enumerate(p.PANELS):
        for k, part in enumerate(p.REGIONS):
            v = values[:, j, k]
            counts = tally(v[:, 0, 0] - base[:, 0, 0])
            row(f"{panel} {part} {counts}", v.mean(0))
        diff = values[:, j, 1, 0, 0] - values[:, j, 2, 0, 0]
        print("lower vs whole", panel, tally(diff), "mean", round(diff.mean(), 4))

    # Exploratory. How often did the choice help with neither strong 2 available?
    other = np.array(
        [all(list(refs)[i] not in ("p5", "40.03a") for i in ids) for ids in p.FOURS]
    )
    print("Without p5 and 40.03a", other.sum(), "sets")
    row("Uniform", base[other].mean(0))
    for k, part in enumerate(p.REGIONS):
        v = values[other, 1, k]
        row(f"subscripts {part} {tally(v[:, 0, 0] - base[other, 0, 0])}", v.mean(0))


if __name__ == "__main__":
    refs, subs, sources = p.examples()
    picks = p.select(p.similarities(refs, subs), sources)
    report(refs, picks, sources, *evaluate(refs, subs, sources))
