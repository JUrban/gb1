"""Evaluate answer coverage, propagation, review cost and alternative routes."""

from itertools import product
from math import comb

import numpy as np

from archive136 import eligible, responses
from queue136 import collect, queues


def apply(initial, groups, requests, reader):
    """Only free groups with a unanimous orientation can change."""
    selected = set(requests) & reader.keys()
    result = initial.copy()
    for g in groups:
        votes = {
            reader[i // 2][i % 2] ^ b
            for i, b in zip(g.indices, g.bits, strict=True)
            if i // 2 in selected
        }
        if len(votes) == 1:
            result[g.indices] = g.bits ^ votes.pop()
    return result


def score(d, requests, reader):
    v = apply(d.initial, d.groups, requests, reader)
    changed = v != d.initial
    ok = v == d.y
    return (
        len(set(requests) - reader.keys()),
        int((changed & ok).sum()),
        int((changed & ~ok).sum()),
        int(ok.sum()),
        sum(int(ok[p.idx].all()) for p in d.proofs),
    )


def random_gain(d, pool, k, reader):
    """Exact expected net term gain from a uniform k-subset.

    Marginalize the at most three relevant requests per group explicitly.
    Use linearity of expectation even if a request touches two groups.
    """
    total = 0
    pool = set(pool)
    for g in d.groups:
        sites = sorted(pool & set(g.indices // 2) & reader.keys())
        rest = len(pool) - len(sites)
        base = int((d.initial[g.indices] == d.y[g.indices]).sum())
        for mask in product((0, 1), repeat=len(sites)):
            if not 0 <= k - sum(mask) <= rest:
                continue
            selected = {i for i, bit in zip(sites, mask, strict=True) if bit}
            v = apply(d.initial, [g], selected, reader)
            gain = int((v[g.indices] == d.y[g.indices]).sum()) - base
            total += gain * comb(rest, k - sum(mask))
    return total / comb(len(pool), k)


def split(order, photos):
    return [
        i
        for photo in np.unique(photos)
        for i in [j for j in order if photos[2 * j] == photo][:3]
    ]


def one_error(d, requests, correct):
    """Worst cost vs perfect review of one misread formula, including two wrong letters."""
    full = score(d, requests, correct)[3]
    worst = 0
    for i in requests:
        for pair in product((0, 1), repeat=2):
            worst = max(worst, full - score(d, requests, correct | {i: pair})[3])
    return worst


def routes(d, requests, reader):
    for i in requests:
        if i in reader:
            continue
        for g in d.groups:
            for j in g.indices:
                if j // 2 == i:
                    peers = [
                        d.keys[t // 2] + "." + str(t % 2)
                        for t in g.indices
                        if t // 2 in reader
                    ]
                    yield d.keys[i] + "." + str(j % 2), peers


def answer_sets(d):
    return {
        "perfect": {i: tuple(pair) for i, pair in enumerate(d.y.reshape(-1, 2))},
        **{r: responses(d.keys, d.skeleton, r) for r in ("f", "c")},
    }


def main():
    d = collect()
    order = queues(d.groups, d.scores)
    readers = answer_sets(d)
    n = len(d.keys)
    print("abstain, fixes, harms, signs, proofs")
    print("initial", score(d, [], {}))
    for source, r in readers.items():
        print(source, len(r), "all", score(d, range(n), r))
        print(
            "uniform gains at 1,3,6,12",
            *[round(random_gain(d, range(n), k, r), 3) for k in (1, 3, 6, 12)],
        )
    for method, q in order.items():
        print(method, *[d.keys[i] for i in q[:12]])
        for k in (1, 3, 6, 12):
            print(k, *[score(d, q[:k], r) for r in readers.values()])
        print("worst loss at six", one_error(d, q[:6], readers["perfect"]))
        print(
            "three per photograph",
            *[score(d, split(q, d.photos), r) for r in readers.values()],
        )
    print("Wrong groups. First request rank by method.")
    for g in d.groups:
        if np.any(d.y[g.indices] != d.initial[g.indices]):
            print(
                [d.keys[i // 2] + "." + str(i % 2) for i in g.indices],
                {
                    m: min(q.index(i // 2) + 1 for i in g.indices)
                    for m, q in order.items()
                },
            )
    print("Routing")
    pre = eligible(d.keys, d.skeleton)
    for name in ("f", "c"):
        r = readers[name]
        print(
            name,
            "both signs agree with key",
            sum(int(v == readers["perfect"][i]) for i, v in r.items()),
            "of",
            len(r),
            "formulas",
        )
        print(
            name,
            "alternatives for proof requests",
            list(routes(d, order["proof"][:6], r)),
        )
        for pool in (pre, set(r)):
            print(name, len(pool), "uniform at 6", round(random_gain(d, pool, 6, r), 3))
            for method, rank in queues(d.groups, d.scores, pool).items():
                q = rank[:6]
                print(
                    method,
                    *[d.keys[i] for i in q],
                    "at 3, 6, split",
                    score(d, q[:3], r),
                    score(d, q, r),
                    score(d, split(rank, d.photos), r),
                )
                if method == "proof":
                    print("worst loss", one_error(d, q, readers["perfect"]))
                    print(
                        "changes by request",
                        [(d.keys[i], score(d, [i], r)[1:3]) for i in q],
                    )


if __name__ == "__main__":
    main()
