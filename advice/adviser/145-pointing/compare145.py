"""Post-score controls and a reader receiving at most three named points."""

from itertools import product

import numpy as np

import point145 as p
import triples145 as t


def read_pointed(sites, pages, questions, points, replies):
    """Full-resolution x per request. Empty replies cost a question but supply no ink."""
    order = p.c.stream.indexed(sites)
    if len(questions) != 3 or any(
        q not in ids for q, ids in zip(questions, order, strict=True)
    ):
        raise ValueError("expected one request per photograph")
    sources = [
        (sites[q], x // 2, name)
        for q, x, name in zip(questions, points, replies, strict=True)
        if name
    ]
    if not sources:
        return np.full(len(sites), "")
    examples, xs, labels = zip(*sources, strict=True)
    targets = p.automatic(sites, pages)["box"]
    a = p.c.patch_view(p.patches(sites, pages, targets), "centre")
    b = p.c.patch_view(p.patches(examples, pages, xs), "centre")
    sim = p.c.r.optical.similarity(a, b)
    return np.asarray(labels)[sim.argmax(1)]


def by_photo(keep, order, old, new):
    return [
        (
            int((keep[ix] & ~old[ix] & new[ix]).sum()),
            int((keep[ix] & old[ix] & ~new[ix]).sum()),
        )
        for ix in order
    ]


def compare(sites, y, slots, sims):
    order = p.c.stream.indexed(sites)
    qs, ok = p.panel(sites, slots, sims)
    proposal = sims["centre"]["box", "mark"]
    pred = p.read(proposal, qs, y[qs])
    pages = p.placement.masks(sites)
    points = 2 * p.placement.marked(slots)[qs]
    direct = read_pointed(sites, pages, qs, points, y[qs])
    np.testing.assert_array_equal(direct, pred)
    print("three points only", int((ok & (direct == y)).sum()))
    print("fixed narrow, manually replaced examples, correct")
    for bits in product([False, True], repeat=3):
        mix = sims["centre"]["box", "box"].copy()
        cols = [q for q, flag in zip(qs, bits, strict=True) if flag]
        mix[:, cols] = proposal[:, cols]
        right = p.read(mix, qs, y[qs]) == y
        print("".join(y[cols]) or "none", int((ok & right).sum()))

    triples = np.array(list(product(*order)))
    same = (y[triples] == y[qs]).all(1)
    _, codes = np.unique(y, return_inverse=True)
    comparisons = {
        "full-offset": sims["full"][t.ORIG],
        "full-mass": sims["full"]["mass", "mass"],
        "full-mass-mark": sims["full"]["mass", "mark"],
        "full-box-mark": sims["full"]["box", "mark"],
        "centre-box": sims["centre"]["box", "box"],
    }
    print(
        "baseline, fixes/harms on fixed photo groups, paired summary on all and MSA triples"
    )
    for name, base in comparisons.items():
        old = p.read(base, qs, y[qs]) == y
        rows = []
        for start in range(0, len(triples), 2048):
            q = triples[start : start + 2048]
            rows.append(
                t.paired(t.correct(base, q, codes), t.correct(proposal, q, codes))
            )
        summary = np.concatenate(rows)
        print(
            name,
            by_photo(ok, order, old, pred == y),
            t.summarize(summary),
            t.summarize(summary[same]),
        )


if __name__ == "__main__":
    sites, y, slots = p.c.diagrams()
    sims = p.prepare(sites, slots)
    p.fixed(sites, y, slots, sims)
    t.report(sites, y, slots, sims)
    compare(sites, y, slots, sims)
