"""Agreement compared to a random placement of votes with the same overall side counts."""
from collections import Counter
from fractions import Fraction
from math import comb

CATEGORIES = ("chain", "transcription", "undecided")


def law(n, row, col):
    """Integer weights on numbers of agreements for the overlap of two fixed-size subsets."""
    if not all(type(v) is int and 0 <= v <= n for v in (n, row, col)):
        raise ValueError("Invalid margins")
    low = max(0, row + col - n)
    high = min(row, col)
    counts = {n-row-col+2*x: comb(row, x)*comb(n-row, col-x) for x in range(low, high+1)}
    assert sum(counts.values()) == comb(n, col)
    return counts


def fixed(matrix):
    (a, b), (c, d) = matrix
    if not all(type(x) is int and x >= 0 for x in (a, b, c, d)):
        raise ValueError("Expected counts")
    n, hits = a+b+c+d, a+d
    result = dict(table=matrix, common=n, matches=hits, both_transcription=d)
    if n == 0:
        return dict(result, observed=None, expected=None, upper=None, excess=None)
    distribution = law(n, a+b, a+c)
    total = sum(distribution.values())
    mean = Fraction(sum(k*v for k, v in distribution.items()), total)
    assert mean == Fraction((a+b)*(a+c)+(c+d)*(b+d), n)
    tail = Fraction(sum(v for k, v in distribution.items() if k >= hits), total)
    return dict(result, observed=round(hits/n, 6), expected=round(float(mean/n), 6),
                excess=round(float((hits-mean)/n), 6), upper=round(float(tail), 8), exact_upper=str(tail))


def agreement(pairs):
    counts = Counter(pairs)
    if any(a not in CATEGORIES or b not in CATEGORIES for a, b in counts):
        raise ValueError("Invalid side")
    table = [[counts[x, y] for y in CATEGORIES] for x in CATEGORIES]
    return dict(order=CATEGORIES, coverage=table, n=counts.total(),
                common_decisions=fixed([r[:2] for r in table[:2]]))
