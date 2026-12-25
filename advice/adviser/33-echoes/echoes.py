"""Look up other rows. Visual functions use only addresses and ink."""

from collections import Counter, defaultdict
from math import log

import numpy as np


def objects(keys, addresses, view):
    index = defaultdict(list)
    for i, k in enumerate(keys):
        if k[2] == view:
            index[tuple(k[:2])].append(i)
    order = (lambda i: (keys[i, 4], keys[i, 3])) if view else lambda i: keys[i, 3]
    return [sorted(index[a], key=order) for a in addresses]


def starts(groups, n):
    counts = np.maximum(0, np.array(list(map(len, groups)), dtype=int) + 1 - n)
    available = np.flatnonzero(counts)
    blocks = np.cumsum(counts) - counts
    offsets = 0
    idx = []
    for group, c in zip(groups, counts, strict=True):
        idx.extend(range(offsets, offsets + c))
        offsets += len(group)
    return available, blocks[available], np.array(idx, dtype=int)


def names():
    return [(n, reverse) for n in (1, 2, 3) for reverse in range(1 + (n > 1))]


def ordered_scores(q, g, vectors, block=32):
    """Max of mean cosine over all window pairs per query and example, for widths 1 to 3."""
    scores = {(n, rev): np.full((len(q), len(g)), -np.inf) for n, rev in names()}
    gs = {n: starts(g, n) for n in (1, 2, 3)}
    bank = vectors[[i for row in g for i in row]]
    for i in range(0, len(q), block):
        rows = q[i : i + block]
        x = vectors[[j for row in rows for j in row]]
        cosine = x @ bank.T
        for (n, rev), matrix in scores.items():
            qr, qb, qi = starts(rows, n)
            gr, gb, gi = gs[n]
            if not len(qr) or not len(gr):
                continue
            val = np.zeros((len(qi), len(gi)))
            for d in range(n):
                val += cosine[qi[:, None] + d, gi[None, :] + (n - 1 - d if rev else d)]
            val = np.maximum.reduceat(val, gb, axis=1)
            matrix[np.ix_(i + qr, gr)] = np.maximum.reduceat(val, qb, axis=0) / n
    return scores


def rotation(addresses, counts, folds):
    idx = defaultdict(list)
    for i, a in enumerate(addresses):
        idx[folds[a[0]]].append(i)
    target = np.empty(len(addresses), dtype=int)
    for ids in idx.values():
        if len(ids) < 2:
            raise ValueError("no other row")
        ids.sort(key=lambda i: (counts[i], addresses[i]))
        target[ids] = ids[1:] + ids[:1]
    return target


def grams(line, n):
    # Mapping from physical word index to spelling. Holes break the match.
    return {
        tuple(line[j + d] for d in range(n))
        for j in line
        if all(j + d in line for d in range(n))
    }


def text_scores(first, examples, permitted):
    """IDF of shared words. Double the weight for words in a shared consecutive pair."""
    words = [set(t.values()) for t in examples]
    pairs = [grams(t, 2) for t in examples]
    result = np.full((len(first), len(examples)), -np.inf)
    cache = {}
    for i, query in enumerate(first):
        key = permitted[i].tobytes()
        if key not in cache:
            ids = np.flatnonzero(permitted[i])
            freq = Counter(w for j in ids for w in words[j])
            cache[key] = (
                ids,
                {w: 1 + log((len(ids) + 1) / (count + 1)) for w, count in freq.items()},
            )
        ids, idf = cache[key]
        q = set(query)
        steps = grams(dict(enumerate(query)), 2)
        for j in ids:
            shared = q & words[j]
            if shared:
                extra = {w for pair in steps & pairs[j] for w in pair}
                result[i, j] = sum(idf[w] * (1 + (w in extra)) for w in sorted(shared))
    return result


def selection(scores, allowed, limit=3):
    """The gallery must be sorted by (page,row) for ties. Never return an absent window."""
    if scores.shape != allowed.shape:
        raise ValueError("mask shape")
    result = []
    for row, valid in zip(scores, allowed, strict=True):
        active = np.flatnonzero(valid & np.isfinite(row))
        result.append(active[np.argsort(-row[active], kind="stable")[:limit]].tolist())
    return result


def visual(keys, vectors, queries, examples, folds):
    for t, prefix in enumerate(("token", "component")):
        q = objects(keys, queries, t)
        g = objects(keys, examples, t)
        perm = rotation(queries, list(map(len, q)), folds)
        for (n, r), scores in ordered_scores(q, g, vectors).items():
            key = f"{prefix}_{n}"
            if r:
                yield key + "_reversed", scores, None
            else:
                yield key, scores, None
                yield key + "_rotated", scores[perm], perm
