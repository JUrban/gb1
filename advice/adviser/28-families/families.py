"""Generate unseen German spelling proposals without a dictionary or query text."""

from collections import defaultdict
from itertools import permutations

import numpy as np

ENDING = (
    ("", "e", "n", "en", "er", "es", "em", "s"),
    ("ung", "ungen", "en", "t", "et"),
)


def edits(src):
    """Deduplicate proposals. Describe the change starting after the longest shared prefix."""
    found = {}
    for group in ENDING:
        for old, new in permutations(group, 2):
            stem = src[: len(src) - len(old)]
            if not src.endswith(old) or len(stem) < 4 or not stem.isalpha():
                continue
            word = stem + new
            i = len(stem)
            while i < min(len(src), len(word)) and src[i] == word[i]:
                i += 1
            found[word] = (src[:i], (src[i:], word[i:]))
    return found


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-10)


def build(gallery):
    """Each training prefix votes at most once per exchange, no matter how often written."""
    known = set(gallery)
    sources = defaultdict(list)
    peers = defaultdict(set)
    pairs = defaultdict(dict)
    for src in sorted(known):
        for dest, (base, change) in edits(src).items():
            peers[dest].add(src)
            if dest not in known:
                sources[dest].append((src, change))
            else:
                pairs[change][base] = (src, dest)
    return dict(sources), dict(peers), dict(pairs)


def fit(labels, features):
    X = unit(features)
    vocab, inv = np.unique(labels, return_inverse=True)
    by = {w: np.flatnonzero(inv == i) for i, w in enumerate(vocab)}
    means = {w: X[idx].mean(axis=0) for w, idx in by.items()}
    donors, peers, pairs = build(vocab)
    deltas = {
        e: np.mean([means[t] - means[s] for s, t in m.values()], axis=0)
        for e, m in pairs.items()
    }
    changes = sorted({e for d in donors.values() for _, e in d})
    c = {e: i for i, e in enumerate(changes)}
    shift = np.stack(
        [deltas.get(e, np.zeros(X.shape[1], dtype=X.dtype)) for e in changes]
    )
    counts = np.array([len(pairs.get(e, {})) for e in changes])
    starts = []
    idx = []
    shift_id = []
    for w in sorted(donors):
        starts.append(len(idx))
        for src, change in donors[w]:
            idx.extend(by[src])
            shift_id.extend([c[change]] * len(by[src]))
    return {
        "X": X,
        "vocab": vocab,
        "by": by,
        "donors": donors,
        "peers": peers,
        "novel": np.array(sorted(donors)),
        "delta": shift,
        "count": counts,
        "starts": starts,
        "idx": np.asarray(idx),
        "sid": np.asarray(shift_id),
        "rules": changes,
    }


def familiar(Q, bank):
    sim = unit(Q) @ bank["X"].T
    return np.stack([sim[:, g].max(axis=1) for g in bank["by"].values()], axis=1)


def novel(Q, bank, weight, bonus=0.01):
    """Max score over all occurrences capable of generating a given word, sorted by spelling."""
    idx, sid = bank["idx"], bank["sid"]
    x = bank["X"][idx]
    if weight:
        x = unit(x + weight * bank["delta"][sid])
    raw = unit(Q) @ x.T
    raw += bonus * np.log1p(bank["count"][sid])
    return np.maximum.reduceat(raw, bank["starts"], axis=1)


def best(scores, k):
    # Input columns are in lexical order.
    return np.argsort(-scores, axis=1, kind="stable")[:, :k]
