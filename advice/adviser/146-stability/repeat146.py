"""Integrate over possible clicks before summarizing across question sets."""

from itertools import combinations

import numpy as np

import ink146 as ink

FIELDS = (
    "correct",
    "change",
    "same_wrong",
    "same_wrong_missing",
    "same_wrong_available",
)


def crop(x, r):
    n = x.shape[-1] // 2
    if not 0 <= r <= n or x.shape[-1] != 2 * n + 1:
        raise ValueError("bad shift radius")
    return x[..., n - r : n + r + 1]


def winner(scores):
    """For each target and example, integrate its conditional win probability."""
    n, k, L = scores.shape
    out = np.zeros((n, k))
    for j in range(k):
        given = np.ones((n, L))
        for h in range(k):
            if h == j:
                continue
            # A tie beats only an example later in request order.
            a, b = scores[:, j, :, None], scores[:, h, None, :]
            given *= (a >= b if h > j else a > b).mean(-1)
        out[:, j] = given.mean(-1)
    return out


def measures(right, agree, missing):
    wrong = agree - right**2
    unavailable = wrong * missing
    return (right, 1 - agree, wrong, unavailable, wrong - unavailable)


def fixed_stats(scores, answers, truth):
    weights = winner(scores)
    np.testing.assert_allclose(weights.sum(1), 1, atol=1e-12)
    names, idx = np.unique(answers, return_inverse=True)
    prob = weights @ (idx[:, None] == np.arange(len(names)))
    right = (prob * (truth[:, None] == names)).sum(1)
    agree = (prob**2).sum(1)
    return np.array(measures(right, agree, ~np.isin(truth, names))).sum(1)


def fixed_report(panel):
    q = panel.questions
    ok = panel.recipients
    y = panel.y
    print(
        "fixed",
        len(q),
        "recipients",
        int(ok.sum()),
        "missing",
        int((ok & ~np.isin(y, y[q])).sum()),
    )
    print("method radius", *FIELDS)
    base = panel.auto[ok][:, q, None]
    print("automatic", 0, *fixed_stats(base, y[q], y[ok]).round(4))
    for name, x in ink.methods(ink.fixed(panel)):
        for r in (0, 2, 5):
            print(name, r, *fixed_stats(crop(x[ok], r), y[q], y[ok]).round(4))


def triple_winners(groups):
    """One probability tensor per winning photo for one target.

    Axis i of the result indexes the requested site on photo i.
    Each matrix product sums over the possible x of the example in
    that photo, with two independent opposing clicks.
    """
    if len(groups) != 3 or len({g.shape[1] for g in groups}) != 1:
        raise ValueError("expected three groups with a common number of shifts")
    L = groups[0].shape[1]
    out = []
    ordered = [np.sort(g, axis=-1) for g in groups]
    for i, a in enumerate(groups):
        counts = []
        for h, b in enumerate(ordered):
            if h == i:
                continue
            side = "left" if h < i else "right"
            counts.append(
                np.stack([np.searchsorted(row, a, side) for row in b], axis=-1).astype(
                    float
                )
            )
        votes = counts[0].swapaxes(1, 2) @ counts[1]
        out.append(np.moveaxis(votes, 0, i) / L**3)
    return out


def triple_stats(x, y, order, match):
    """Return the means for all triples and for those with specified replies."""
    names = np.ix_(*(y[ix] for ix in order))
    # Membership depends on names, never on shifts or winner scores.
    subset = (names[0] == match[0]) & (names[1] == match[1]) & (names[2] == match[2])
    if not subset.any():
        raise ValueError("empty requested name stratum")
    equal = {(i, j): names[i] == names[j] for i, j in combinations(range(3), 2)}
    totals = np.zeros((2, len(FIELDS)))
    for t, letter in enumerate(y):
        # Mask out the three queried targets after forming the three-way grid.
        w = triple_winners([x[t, ix] for ix in order])
        present = [a == letter for a in names]
        right = sum(a * b for a, b in zip(w, present, strict=True))
        agree = sum(a * a for a in w)
        for (i, j), same in equal.items():
            agree += 2 * w[i] * w[j] * same
        missing = ~(present[0] | present[1] | present[2])
        incl = np.ix_(*(ix != t for ix in order))
        matched = subset[incl]
        for col, values in enumerate(measures(right, agree, missing)):
            unasked = values[incl]
            totals[0, col] += unasked.sum()
            totals[1, col] += unasked[matched].sum()
    return totals / np.array([[subset.size], [subset.sum()]])


def sweep(panel):
    print("method radius", *FIELDS, "| MSA", *FIELDS)

    def emit(name, r, x):
        a, b = triple_stats(x, panel.y, panel.order, panel.y[panel.questions])
        print(name, r, *a.round(4), "|", *b.round(4))

    emit("automatic", 0, panel.auto[..., None])
    for name, x in ink.methods(panel):
        for r in (0, 2, 5):
            emit(name, r, crop(x, r))


if __name__ == "__main__":
    diagrams = ink.diagrams()
    fixed_report(diagrams)
    fixed_report(ink.located())
    sweep(diagrams)
