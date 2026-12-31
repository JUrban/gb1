"""Exploratory attribution of the accuracy gap using the two intact score terms."""

import numpy as np

import bend180 as b

c = b.c


def combine(parts, start, end, norm=None):
    """Start, switch upper alone, switch lower alone, end."""
    u = [start, end, start, end]
    l = [start, start, end, end]
    out = parts[:, u, 0] + parts[:, l, 1]
    if norm is not None:
        out /= np.sqrt(norm[u, 0] + norm[l, 1])
    return out


def attribution(x):
    """For each half average the gains when switching first and switching last."""
    start, upper, lower, end = x
    return np.array(
        [(upper - start + end - lower) / 2, (lower - start + end - upper) / 2]
    )


def decisions(text, pool, refs, end, normalize):
    """All list 2s carry equal weight under 178's omissions at center."""
    q = [text.samples[i * c.N + b.f.m.CENTER] for i in b.f.m.groups(text.marks)["list"]]
    twos = []
    for keep in (False, True):
        parts = b.intact(text, refs, keep)
        norm = None
        if normalize:
            vectors = np.array([b.parts(x, keep) for x in refs.values()])
            norm = (vectors**2).sum(axis=2)
        twos.append(
            combine(parts, list(refs).index("40.03b"), list(refs).index(end), norm)
        )
    scores = np.stack(twos)
    four = c.a.scores(q, [pool.fours[pool.names.index("40.p2")]])
    size = np.stack([c.s.measurements(x) for x in q])
    result = []
    for masks, digits in pool.banks:
        ends = pool.endings[8]
        options = ends + [masks[i] for i in np.flatnonzero(digits == 8)]
        v = np.stack([c.s.measurements(x) for x in options])
        weights = c.s.weights(size, v[: len(ends)], v[len(ends) :])[-1]
        votes = c.s.winners([scores, four, c.a.scores(q, options)])[:, :, 0, :]
        result.append(np.einsum("qse,qe->qs", votes == 2, weights))
    return 100 * np.mean(result, axis=(0, 1))


def report(text, pool, refs):
    print(
        "list right %, start / upper only / lower only / end, then upper and lower gains in points"
    )
    for end in ("40.03a", "p5"):
        for normalize in (False, True):
            x = decisions(text, pool, refs, end, normalize)
            print(
                end, "unit" if normalize else "sum", x.round(3), attribution(x).round(3)
            )


if __name__ == "__main__":
    _, text, _, pool = c.inputs()
    report(text, pool, b.references(pool))
