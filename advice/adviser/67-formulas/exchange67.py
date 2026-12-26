"""Exploratory sensitivity to which unit supplied the examples."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from math import factorial, lcm

from compare67 import (
    PLANT,
    analyze,
    copy_sets,
    credit,
    galleries,
    index,
    predictions,
    read,
)


def exchange(scores):
    """Exactly count assignments of n sets of examples to n distinct units."""
    n = len(scores)
    scale = lcm(*(v.denominator for row in scores for v in row))
    observed = sum(scores[i][i] for i in range(n))
    histogram = {0: Counter({0: 1})}
    for row in scores:
        next_hist = defaultdict(Counter)
        for used, counts in histogram.items():
            for i, v in enumerate(row):
                bit = 1 << i
                if used & bit:
                    continue
                target = next_hist[used | bit]
                delta = int(v * scale)
                for total, nways in counts.items():
                    target[total + delta] += nways
        histogram = next_hist
    dist = histogram[(1 << n) - 1]
    assert sum(dist.values()) == factorial(n)
    assert (
        Fraction(sum(k * v for k, v in dist.items()), scale * factorial(n))
        == sum(map(sum, scores)) / n
    )
    return {
        "assignments": factorial(n),
        "at_least_observed": sum(v for k, v in dist.items() if k >= scale * observed),
        "observed": round(float(observed), 6),
        "mean": round(float(sum(map(sum, scores)) / n), 6),
    }


def summary():
    text, _, batch, _ = read()
    sets = copy_sets(text, batch)
    groups = index(PLANT)
    units = list(groups)
    omitted = {x.address for x in batch}
    examples = galleries(text, groups, omitted)
    full = {analyze(t)[0] for a, t in text.items() if a not in omitted}
    full.discard(None)
    scores = [[Fraction() for _ in units] for _ in units]
    seen = Counter()
    for x in batch:
        candidates, choices = predictions(x.damage, examples)
        key = analyze(x.original)[0]
        for i, g in enumerate(units):
            scores[units.index(x.unit)][i] += credit(choices[g], key)
        if len(candidates) == 1:
            continue
        seen["ambiguous"] += 1
        available = full & candidates
        if available == {key}:
            seen["only source seen"] += 1
        elif key in available:
            seen["source and rivals seen"] += 1
        elif available:
            seen["only rivals seen"] += 1
        else:
            seen["none seen"] += 1
        if not sets[x.address][1]:
            seen["no complete arrow match"] += 1
        if not sets[x.address][0]:
            seen["no complete strict match"] += 1
    diffs = {
        u: scores[i][i] - (sum(scores[i]) - scores[i][i]) / (len(units) - 1)
        for i, u in enumerate(units)
    }
    return {
        "all 26 omitted from tree search": seen,
        "assignment check": exchange(scores),
        "local minus average other unit": {
            u: round(float(d), 6) for u, d in diffs.items()
        },
        "sum without two best units": round(float(sum(sorted(diffs.values())[:-2])), 6),
    }


if __name__ == "__main__":
    print(json.dumps(summary(), sort_keys=True, indent=2))
