"""Bounds on the effect of reading order. Never use as a decoder or in the reader packet."""

import itertools
from collections import Counter, defaultdict


def moves(order, i, j):
    """First to last, last to first, or exchange endpoints. Leave interior order alone."""
    a = order[i]
    b = order[j]
    mid = order[i + 1 : j]
    return {(b, *mid, a), (*mid, b, a), (b, a, *mid)}


def optimum(ref, rows, pairs):
    """Exact infix edit distance and number not found over nonoverlapping moves.

    Columns carry separately the best edit cost and most matched reference words.
    An edge presents one whole interval in one order. At a join retain the best
    value for each reference prefix independently. Starting or ending inside an
    edge is allowed for infix scoring.
    """
    order = sorted(rows)
    ends = defaultdict(set)
    pos = {r: i for i, r in enumerate(order)}
    for a, b in pairs:
        i, j = pos[a], pos[b]
        if i >= j:
            raise ValueError("inverted pair")
        ends[i].add(j)
    n = len(ref)
    best = n
    pending = {0: (list(range(n + 1)), [0] * (n + 1))}
    for i, k in enumerate(order):
        base = pending.pop(i)
        edges = [(i + 1, (k,))]
        for j in ends[i]:
            edges.extend((j + 1, seq) for seq in moves(order, i, j))
        for dest, seq in edges:
            edits, hits = base
            for w in itertools.chain.from_iterable(rows[r] for r in seq):
                e = [0]
                h = [0]
                for t, r in enumerate(ref):
                    e.append(min(e[-1] + 1, edits[t + 1] + 1, edits[t] + int(w != r)))
                    h.append(max(h[-1], hits[t + 1], hits[t] + int(w == r)))
                edits, hits = e, h
                best = min(best, e[-1])
            if dest in pending:
                pe, ph = pending[dest]
                pending[dest] = (list(map(min, edits, pe)), list(map(max, hits, ph)))
            else:
                pending[dest] = (edits, hits)
    return [best, n - pending[len(order)][1][-1]]


def bounds(ref, data, pages):
    rows = {}
    overlap = []
    local = []
    for p in pages:
        base = len(rows)
        span = data[p]
        keys = sorted(span["tokens"])
        convert = {k: i + base for i, k in enumerate(keys)}
        rows.update({convert[k]: span["tokens"][k] for k in keys})
        overlap.extend((convert[i], convert[j]) for i, j in span["pairs"])
        local.extend(
            (convert[i], convert[j])
            for i, j in itertools.combinations(keys, 2)
            if j - i <= 3
        )
    bag = Counter(itertools.chain.from_iterable(rows.values()))
    floor = sum((Counter(ref) - bag).values())
    answer = {
        "in_order": optimum(ref, rows, []),
        "overlap_moves": optimum(ref, rows, overlap),
        "near_or_overlap": optimum(ref, rows, set(local + overlap)),
        "irrecoverable_by_permutation": floor,
    }
    if not (
        floor
        <= answer["near_or_overlap"][1]
        <= answer["overlap_moves"][1]
        <= answer["in_order"][1]
    ):
        raise ValueError("invalid bound")
    return answer
