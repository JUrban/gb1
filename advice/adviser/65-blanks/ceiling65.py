"""One-word certificates and optimal answer lengths for word-edit distance.

ref and hyp are sequences of normalized word strings. Use excerpt=False for
global edit distance. Excerpt mode matches score1927.pieces. No file access.
"""

from typing import NamedTuple

import numpy as np


class Bounds(NamedTuple):
    cost: int
    required: int
    repairable: int


def best(x, y):
    if x is None or (y is not None and y.cost < x.cost):
        return y
    if y is None or x.cost < y.cost:
        return x
    return Bounds(x.cost, x.required & y.required, x.repairable | y.repairable)


def extend(s, flag=0, equal=False):
    if s is None:
        return None
    if equal:
        return Bounds(s.cost, s.required | flag, s.repairable)
    return Bounds(s.cost + 1, s.required, s.repairable | flag)


def check(excerpt, cuts, gap):
    if not excerpt and cuts:
        raise ValueError("global distance needs zero cuts")
    if cuts < 0 or gap < 1:
        raise ValueError("bad gap or cut count")


def probe(ref, hyp, excerpt=False, cuts=0, gap=15):
    """Intersection of exact hits and union of unequal diagonals on optimal paths.

    Position j in the reading is bit 1 << j. No substitution can ever improve
    a site missing from the second mask, even with an unlimited vocabulary.
    """
    check(excerpt, cuts, gap)
    m = len(hyp)
    prev = [[Bounds(0 if excerpt else j, 0, 0) for j in range(m + 1)]]
    prev.extend([[None] * (m + 1) for _ in range(cuts)])
    for i, x in enumerate(ref, 1):
        current = []
        for k, before in enumerate(prev):
            row = [extend(before[0])]
            jump = None
            for j, y in enumerate(hyp, 1):
                take = extend(before[j - 1], 1 << (j - 1), x == y)
                v = best(take, best(extend(before[j]), extend(row[-1])))
                if k and i < len(ref) and j >= gap:
                    jump = best(jump, current[k - 1][j - gap])
                    v = best(v, jump)
                row.append(v)
            current.append(row)
        prev = current
    ans = None
    for row in prev:
        for state in row if excerpt else row[-1:]:
            ans = best(ans, state)
    assert not ans.required & ans.repairable
    return ans


def minimum(ref, hyp, marked, lo=1, hi=1, *, excerpt=False, cuts=0, gap=15):
    """Minimize cost jointly over all marked slots, each emitting lo..hi words.

    Each required wildcard emits one arbitrary word, an optional one may
    instead emit nothing. In a skipped passage all optional words may be
    emitted without cost. The maximum length therefore suffices for testing
    the minimum gap. Free ends also permit unused wildcards.
    """
    check(excerpt, cuts, gap)
    if not 0 <= lo <= hi or not set(marked) <= set(range(len(hyp))):
        raise ValueError("invalid width or slot")
    expanded = []
    for j, y in enumerate(hyp):
        if j in marked:
            expanded.extend((None, t >= lo) for t in range(hi))
        else:
            expanded.append((y, False))
    # D[k,i] after each column holds the minimum over all prefixes and
    # assignments using k cuts and consuming i reference words.
    n = len(ref)
    idx = np.arange(n + 1, dtype=np.int64)
    inf = 10**9
    d = np.full((cuts + 1, n + 1), inf, dtype=np.int64)
    d[0] = idx
    jump = np.full((cuts, max(0, n - 1)), inf, dtype=np.int64)
    history = [d] if cuts else []
    result = int(d[0, n])
    targets = np.asarray(ref, dtype=object)
    for j, (y, optional) in enumerate(expanded, 1):
        col = d + int(not optional)
        diag = d[:, :-1] if y is None else d[:, :-1] + (targets != y)
        np.minimum(col[:, 1:], diag, out=col[:, 1:])
        if excerpt:
            col[0, 0] = 0
        if cuts and j >= gap:
            np.minimum(jump, history[j - gap][:-1, 1:n], out=jump)
            np.minimum(col[1:, 1:n], jump, out=col[1:, 1:n])
        # Complete any number of missing reference words at unit cost.
        d = np.minimum.accumulate(col - idx, axis=1) + idx
        if cuts:
            history.append(d)
        end = int(d[:, n].min())
        result = min(result, end) if excerpt else end
    return result
