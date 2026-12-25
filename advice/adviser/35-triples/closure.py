"""Finite checks for the ordered witness construction. No text or images required."""

import itertools
import json


def triples(k):
    return sorted(
        itertools.product(range(1, k + 1), repeat=3), key=lambda p: (max(p), p)
    )


def interval(lo, hi):
    if not 0 <= lo < hi:
        raise ValueError("increasing sizes required")
    # Keep the shells between the two cube sizes.
    return [t for t in triples(hi) if max(t) > lo]


def step(lo, hi, witnesses):
    """Issue successive labels to fresh objects without counting an old witness twice."""
    rows = interval(lo, hi)
    names = {j: j for j in range(1, hi + 1)}
    named = []
    for q in rows:
        a, b = witnesses(q)
        for obj in [a, b]:
            if obj not in names:
                names[obj] = len(names) + 1
        named.append((q, names[a], names[b]))
    return len(names), named


def size_example(k):
    """A closed system for ∀xyz∃uv [P(u) and not P(v)] on a k-element domain."""
    if k < 2:
        raise ValueError("two distinct witnesses needed")
    subsets = 0
    for assignment in itertools.product((False, True), repeat=k):
        # The matrix ignores x,y,z. A single witness pair works for every triple.
        if any(
            assignment[u] and not assignment[v]
            for u, v in itertools.product(range(k), repeat=2)
        ):
            subsets += 1
    return {
        "size": k,
        "interpretations": 2**k,
        "satisfying": subsets,
        "valid": subsets == 2**k,
    }


def report():
    seq = triples(4)
    if not seq.index((1, 2, 3)) < seq.index((1, 3, 1)) < seq.index((1, 1, 4)):
        raise ValueError("failed page 98")
    # Compare with explicit sorting of the cube. Every shell is an initial segment extension.
    intervals = []
    for lo, hi in [(0, 1), (1, 3), (3, 4), (3, 5), (3, 55)]:
        batch = interval(lo, hi)
        if (
            len(batch) != hi**3 - lo**3
            or batch[0] != (1, 1, lo + 1)
            or batch[-1] != (hi, hi, hi)
        ):
            raise ValueError("ordering failed")
        intervals.append(
            {
                "previous": lo,
                "current": hi,
                "first": batch[0],
                "last": batch[-1],
                "count": len(batch),
            }
        )
    sizes = []
    for n_new in range(53):
        fresh = iter([("new", i) for i in range(n_new)])
        k, _ = step(1, 3, lambda q, fresh=fresh: (next(fresh, 1), next(fresh, 1)))
        sizes.append(k)
    return {
        "page98_ranks": {
            "".join(map(str, p)): seq.index(p) + 1
            for p in [(1, 2, 3), (1, 3, 1), (1, 1, 4)]
        },
        "intervals": intervals,
        "distinct_sizes_before_using_no_finite_model": sorted(set(sizes)),
        "distinguish_satisfiability_and_validity": [
            size_example(k) for k in range(2, 7)
        ],
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
