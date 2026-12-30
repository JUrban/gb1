"""After finding tiny shifts at the three requested sites, vary those three x's."""

from itertools import product

import numpy as np

import point145 as p


def scores(sim, answers, y, ok):
    """Sites × choices × examples, with the same perturbation choices for each name."""
    a, b, d = sim.shape
    if d != 3 or a != len(y):
        raise ValueError("need scores for each target against three examples")
    triples = np.array(list(product(range(b), repeat=d)))
    picked = sim[:, triples, np.arange(d)]
    pred = answers[picked.argmax(axis=2)]
    return ((pred == y[:, None]) & ok[:, None]).sum(0)


def compare(sites, y, slots):
    pages = p.placement.masks(sites)
    estimates = p.automatic(sites, pages)
    base = p.patches(sites, pages, estimates["offset"])
    original = {}
    for view in p.VIEWS:
        v = p.c.patch_view(base, view)
        original[view] = {("offset", "offset"): p.c.r.optical.similarity(v, v)}
    qs, ok = p.panel(sites, slots, original)
    marked = p.placement.marked(slots)[qs]
    auto = estimates["box"][qs]
    print("M S A at half scale, automatic and manual", auto, marked)
    for view, mode in (("centre", "box"), ("full", "mass")):
        target = p.c.patch_view(p.patches(sites, pages, estimates[mode]), view)
        for radius in (2, 5):
            xs = (marked + np.arange(-radius, radius + 1)[:, None]).reshape(-1)
            src = [sites[i] for i in qs] * (2 * radius + 1)
            examples = p.c.patch_view(p.patches(src, pages, xs), view)
            sim = p.c.r.optical.similarity(target, examples).reshape(len(y), -1, 3)
            trials = scores(sim, y[qs], y, ok)
            pooled = y[qs][sim.mean(1).argmax(1)]
            print(
                view,
                radius,
                "n",
                len(trials),
                "mean",
                round(float(trials.mean()), 2),
                "min/quartiles/max",
                np.percentile(trials, [0, 25, 50, 75, 100]),
                "nominal",
                int(trials[len(trials) // 2]),
                "beat 82",
                int((trials > 82).sum()),
                "reach 86",
                int((trials >= 86).sum()),
                "pooled",
                int(((pooled == y) & ok).sum()),
            )


if __name__ == "__main__":
    compare(*p.c.diagrams())
