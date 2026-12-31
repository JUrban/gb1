"""Which readings change if the draws of 2 and 8 stay fixed?"""

import numpy as np

import choice177 as c


def draws(samples, pool, bank):
    """Create one index per ending/formula pair, splitting ties by duplication."""
    refs, digits = bank
    masks = list(pool.fours)
    pairs = {}
    for d in (2, 8):
        start = len(masks)
        masks.extend(pool.endings[d])
        split = len(masks)
        masks.extend(ref for ref, y in zip(refs, digits, strict=True) if y == d)
        pairs[d] = np.array(
            [(i, j) for i in range(start, split) for j in range(split, len(masks))]
        ).T
    desc = c.t.s.r.descriptor
    features = [np.stack([desc(x, keep) for x in masks]) for keep in (False, True)]
    geometry = np.stack([c.s.measurements(x) for x in masks])
    for q in samples:
        distances = ((geometry - c.s.measurements(q)) ** 2).sum(1)
        selected = []
        for d in (2, 8):
            left, right = pairs[d]
            gap = distances[left] - distances[right]
            first = np.where(gap <= 1e-10, left, right)
            second = np.where(gap >= -1e-10, right, left)
            selected.append(
                first if np.array_equal(first, second) else np.r_[first, second]
            )
        ix = np.ix_(selected[0], np.arange(10), selected[1])
        votes = []
        for keep, feat in zip((False, True), features, strict=True):
            dist = ((feat - desc(q, keep)) ** 2).sum(1)
            x, y, z = [dist[j] for j in ix]
            votes.append(
                np.select(
                    [
                        x + 2e-10 < np.minimum(y, z),
                        y + 2e-10 < np.minimum(x, z),
                        z + 2e-10 < np.minimum(x, y),
                    ],
                    [2, 4, 8],
                    default=0,
                )
            )
        yield np.where(votes[0] == votes[1], votes[0], 0)


def transitions(test, pool, winner):
    """Rows are uniform, columns selected. Order is right, other error, skip, false 4."""
    cases = np.zeros((len(test.marks), 4, 4))
    for bank in pool.banks:
        votes = draws(test.samples[c.t.CENTER :: c.N], pool, bank)
        for out, r, calls in zip(cases, test.marks, votes, strict=True):
            status = np.select(
                [calls == r.digit, calls == 0, calls == 4], [0, 2, 3], default=1
            )
            pair = 4 * status + status[:, winner : winner + 1, :]
            out += np.bincount(pair.ravel(), minlength=16).reshape(4, 4) / (
                pair.size * len(pool.banks)
            )
    return cases


def report(train, test, photos, pool):
    fit = c.read(train, pool)
    winner = c.choose(c.rates(train.marks, photos, fit), np.arange(10))
    cases = transitions(test, pool, winner)
    print(
        pool.names[winner],
        "rows uniform, columns chosen: right other-error skip false-4",
    )
    for digits in [(4,), (2, 8), (8,)]:
        group = cases[[r.digit in digits for r in test.marks]]
        print(digits, group.sum(0).round(4), sep="\n")
    print("page row digit, P(call 4) with uniform and chosen examples")
    for r, x in zip(test.marks, cases, strict=True):
        j = 0 if r.digit == 4 else 3
        print(r.page, r.name, r.digit, np.round([x[j].sum(), x[:, j].sum()], 4))


if __name__ == "__main__":
    report(*c.inputs())
