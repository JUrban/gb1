"""H59 design check. Input six aggregate counts for the fresh draws, no proof identifiers."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb

# Rows = fresh once-mended flag. Columns = number of twice-mended flags.
CELLS = tuple(product(range(2), range(3)))
N = 10


def compositions(total, bins):
    if bins == 1:
        yield (total,)
        return
    for k in range(total + 1):
        for rest in compositions(total - k, bins - 1):
            yield (k, *rest)


def margins(counts):
    if (
        len(counts) != 6
        or any(type(x) is not int or x < 0 for x in counts)
        or sum(counts) != N
    ):
        raise ValueError("six nonnegative integer counts summing to ten required")
    before = sum(counts[3:])
    clean, split, marked = (counts[i] + counts[i + 3] for i in range(3))
    gain = 2 * before - 2 * marked - split
    return {
        "fresh_before_marked": before,
        "both_after_blank": clean,
        "both_after_marked": marked,
        "split": N - before + split,
        "gain_in_twentieths": gain,
        "passes": clean >= 5 and marked <= 2 and N - before + split <= 4,
    }


def totals(counts):
    return tuple(
        sum(x for (i, j), x in zip(CELLS, counts, strict=True) if i + j == k)
        for k in range(4)
    )


def assignments(t):
    """Conditional on each proof's total of fresh marks. One of three is assigned to before."""
    n0, n1, n2, n3 = t
    # Of the n1 singletons, a land on before. Of the n2 doubles, b include before.
    for a in range(n1 + 1):
        for b in range(n2 + 1):
            table = (n0, n1 - a, n2 - b, a, b, n3)
            ways = comb(n1, a) * 2 ** (n1 - a) * comb(n2, b) * 2**b
            yield table, ways


def conditional(counts):
    observed = margins(counts)
    t = totals(counts)
    tail = passed = ways = 0
    for candidate, w in assignments(t):
        m = margins(candidate)
        ways += w
        tail += w * (m["gain_in_twentieths"] >= observed["gain_in_twentieths"])
        passed += w * m["passes"]
    assert ways == 3 ** (t[1] + t[2])
    return {
        **observed,
        "fresh_totals": t,
        "one_sided_tail": str(Fraction(tail, ways)),
        "conditional_gate_probability": str(Fraction(passed, ways)),
    }


def scan():
    examples = {}
    gains = Counter()
    for counts in compositions(N, 6):
        m = margins(counts)
        if m["passes"]:
            gains[m["gain_in_twentieths"]] += 1
            examples.setdefault(m["gain_in_twentieths"], counts)
    # Within each fixed set of proof totals the null probability of passing
    # is independent of the assignment actually observed.
    probs = {}
    for t in compositions(N, 4):
        probs[t] = sum(w for c, w in assignments(t) if margins(c)["passes"]) / Fraction(
            3 ** (t[1] + t[2])
        )
    top = max(probs.values())
    return {
        "tables": comb(N + 5, 5),
        "passing_tables": sum(gains.values()),
        "gain_range_in_twentieths": [min(gains), max(gains)],
        "minimum_example": examples[min(gains)],
        "maximum_conditional_gate_probability": str(top),
        "maximizing_fresh_totals": [t for t, x in probs.items() if x == top],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "counts",
        type=int,
        nargs="*",
        help="n00 n01 n02 n10 n11 n12. Leave empty for design scan.",
    )
    args = parser.parse_args()
    print(json.dumps(conditional(args.counts) if args.counts else scan(), indent=2))
