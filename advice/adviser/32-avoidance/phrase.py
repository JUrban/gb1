"""Follow 58.18 across a row break and a page turn. The source is manually ordered."""

import argparse
import json

import numpy as np

from search import QUERIES, load, locate, rank

MARGIN = [(58, 18, 179), (58, 18, 178), (58, 19, 182)]
PROSE = [(59, 4, 42), (59, 4, 43), (59, 4, 35)]
OPENING = [(59, 4, 34), (59, 4, 44)]


def component(keys, q):
    p, r, c = q
    (idx,) = np.flatnonzero((keys[:, :4] == [p, r, 1, c]).all(axis=1))
    return idx


def windows(keys, page):
    """Three adjacent components in a single row in increasing x order."""
    ids = np.flatnonzero((keys[:, 0] != page) & (keys[:, 2] == 1))
    p, r, _, j, x, *_ = keys[ids].T
    ids = ids[np.lexsort((j, x, r, p))]
    trios = np.lib.stride_tricks.sliding_window_view(ids, 3)
    return trios[(keys[trios[:, 0], :2] == keys[trios[:, 2], :2]).all(axis=1)]


def lookup(keys, vectors, src, dest):
    ids = np.flatnonzero((keys[:, 0] != keys[src, 0]) & (keys[:, 2] == 1))
    scores = vectors @ vectors[src]
    order = ids[np.argsort(-scores[ids], kind="stable")]
    out = {
        "component": keys[src].tolist(),
        "pool": len(ids),
        "top5": [keys[h].tolist() for h in order[:5]],
    }
    if dest is not None:
        (r,) = np.flatnonzero(order == dest)
        out.update(rank=int(r + 1), score=round(float(scores[dest]), 6))
    return out


def series(keys, vectors, queries, target):
    pages = {int(keys[i, 0]) for i in queries}
    if len(pages) != 1:
        raise ValueError("use one source page")
    trios = windows(keys, pages.pop())
    scores = vectors @ vectors[queries].T
    means = np.mean(scores[trios, np.arange(3)], axis=1)
    order = np.argsort(-means, kind="stable")
    (r,) = np.flatnonzero((trios[order] == target).all(axis=1))
    return {
        "candidates": len(trios),
        "rank": int(r + 1),
        "top5": [
            [keys[trios[h]][:, :4].tolist(), round(float(means[h]), 6)]
            for h in order[:5]
        ],
    }


def report(keys, vectors):
    left, right, opening = (
        [component(keys, q) for q in side] for side in (MARGIN, PROSE, OPENING)
    )
    if right[0] != locate(keys, 1, (59, 4, 1540)):
        raise ValueError("coordinates have changed")
    extra = {**QUERIES, "D": (59, 4, 1540)}
    return {
        "quartet": {
            tag: {k: o["targets"] for k, o in rank(keys, vectors, t, extra).items()}
            for t, tag in enumerate(["token", "component"])
        },
        "margin_to_prose": [
            lookup(keys, vectors, a, b) for a, b in zip(left, right, strict=True)
        ],
        "prose_to_margin": [
            lookup(keys, vectors, b, a) for a, b in zip(left, right, strict=True)
        ],
        "opening": [lookup(keys, vectors, a, None) for a in opening],
        "same_row_targets": series(keys, vectors, left, right),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("inventory")
    args = parser.parse_args()
    print(json.dumps(report(*load(args.inventory)), indent=2))
