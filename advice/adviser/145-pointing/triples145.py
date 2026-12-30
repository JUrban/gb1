"""Exact comparison over every one-letter-per-photograph request triple."""

from itertools import product

import numpy as np

import point145 as p

ORIG = ("offset", "offset")


def correct(sim, queries, labels):
    """One row per triple. Never score its own three answers."""
    q0, q1, q2 = queries.T
    first, second, third = (sim.T[q] for q in (q0, q1, q2))
    pair = np.where(first >= second, q0[:, None], q1[:, None])
    source = np.where(np.maximum(first, second) >= third, pair, q2[:, None])
    hit = labels[source] == labels
    hit[np.arange(len(queries))[:, None], queries] = False
    return hit


def paired(a, b):
    """For each triple return wins, losses and the two numbers correct."""
    return np.stack([(~a & b).sum(1), (a & ~b).sum(1), a.sum(1), b.sum(1)], axis=1)


def compare(matrices, queries, y, batch=2048):
    # Avoid storing all triples by targets by methods at once.
    _, codes = np.unique(y, return_inverse=True)
    contrasts = [(ORIG, key) for key in matrices if key != ORIG]
    contrasts.extend([((m, m), (m, "mark")) for m in ("mass", "box")])
    parts = {k: [] for k in contrasts}
    for i in range(0, len(queries), batch):
        hits = {
            k: correct(m, queries[i : i + batch], codes) for k, m in matrices.items()
        }
        for old, new in contrasts:
            parts[old, new].append(paired(hits[old], hits[new]))
    return {k: np.concatenate(v) for k, v in parts.items()}


def summarize(rows):
    mean = rows.mean(0)
    delta = rows[:, 3] - rows[:, 2]
    return [
        *(round(float(x), 3) for x in mean),
        int((delta > 0).sum()),
        int((delta == 0).sum()),
        int((delta < 0).sum()),
    ]


def report(sites, y, slots, sims):
    order = p.c.stream.indexed(sites)
    fixed, _ = p.panel(sites, slots, sims)
    queries = np.array(list(product(*order)))
    matched = np.all(y[queries] == y[fixed], axis=1)
    print("all", len(queries), "matched", int(matched.sum()), "per triple", len(y) - 3)
    print(
        "target/example before and after, mean fixes harms old new, wins ties losses, then matched"
    )
    for view, matrices in sims.items():
        for (old, new), rows in compare(matrices, queries, y).items():
            print(
                view,
                "/".join(old),
                "/".join(new),
                *summarize(rows),
                "|",
                *summarize(rows[matched]),
            )


if __name__ == "__main__":
    sites, y, slots = p.c.diagrams()
    report(sites, y, slots, p.prepare(sites, slots))
