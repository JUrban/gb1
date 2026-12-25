"""Follow-ups using the same pixel-retrieved choices and disjoint calibration labels."""

import argparse
import json
from math import floor, sqrt
from pathlib import Path

import numpy as np

from probe45 import (
    alternatives,
    closed,
    digest,
    fixed,
    gm,
    metrics,
    outcome,
    pick,
    setup,
    tally,
)


def shuffled_probability(firsts, cut):
    # In a random permutation the next page-distinct choice is uniform
    # among the choices on all other pages combined.
    if len({page for page, s in firsts}) < 2:
        raise ValueError("two rival pages required")
    prob = 0
    for p, b in firsts:
        events = [c != b and max(b, c) > cut for q, c in firsts if q != p]
        prob += sum(events) / len(events)
    return prob / len(firsts)


def selection(groups, score, width):
    examples = [a for group in groups for a, q in group]
    rows = []
    for block in groups:
        for a, q in block:
            pool = alternatives(q, a, examples, width)
            ranked = sorted(pool, key=lambda e: (-score(q, e)[1], digest(["45", q, e])))
            top = pick(ranked)
            if top:
                rows.append((q, a, *top, pool))
    return rows


def chance(selected, score, cut):
    probs = [
        shuffled_probability([(gm.page(e), score(q, e)[2]) for e in pool], cut)
        for q, a, b, c, pool in selected
    ]
    return {
        "queries": len(probs),
        "expected": round(sum(probs), 5),
        "sd": round(sqrt(sum(p * (1 - p) for p in probs)), 5),
        "always": sum(p == 1 for p in probs),
        "never": sum(p == 0 for p in probs),
    }


def background(gallery, groups):
    keys = [file for block in groups for pair in block for file in pair]
    bank = gm.decode((gallery / "index.json").read_bytes())
    targets = set(keys)
    other = [
        files[0]
        for w, files in bank.items()
        if len(w) >= 2 and w.isalpha() and files and targets.isdisjoint(files)
    ]

    def matrix(strings):
        return np.stack([fixed(gm.crop(gallery, name)) for name in strings])

    sparse = matrix(keys) @ matrix(other).T
    avg = local_means(sparse, list(map(gm.page, keys)), list(map(gm.page, other)))
    return {k: float(v) for k, v in zip(keys, avg, strict=True)}, len(other)


def local_means(sim, pages, other, k=10):
    good = np.asarray(pages)[:, None] != np.asarray(other)[None, :]
    if np.min(good.sum(1)) < k:
        raise ValueError("short background")
    sims = np.where(good, sim, -np.inf)
    return np.partition(sims, -k, axis=1)[:, -k:].mean(1)


def calibrate(rows):
    # Cost at most 7/144 for absent probes. All scores used here exceed -4.
    allowed = floor(len(rows) * 7 / 144)
    top = sorted((max(b, c) for a, b, c in rows if b != c), reverse=True)
    return top[allowed] if len(top) > allowed else -4.0


def compare(calibration, held):
    cut = calibrate(calibration)
    return {
        "cut": round(cut, 8),
        "allowed": len(calibration) * 7 // 144,
        "calibration": tally(calibration, cut),
        "evaluation": tally(held, cut),
    }


def transitions(before, after):
    result = {}
    for name, idx, kind in [
        ("present_right", 0, "right"),
        ("present_wrong", 0, "wrong"),
        ("absent_wrong", 1, "wrong"),
    ]:
        old = {(i) for i, a in enumerate(before) if a[idx] == kind}
        new = {(i) for i, a in enumerate(after) if a[idx] == kind}
        result[name] = {"gained": len(new - old), "lost": len(old - new)}
    return result


def run(gallery):
    pairs, triples = setup(gallery)
    score, width = metrics(gallery)
    _, cut = closed(pairs, score)
    train = selection(pairs, score, width)
    test = selection(triples, score, width)
    avg, count = background(gallery, pairs + triples)

    def values(rows, adjust):
        def val(q, e):
            s = score(q, e)[2]
            return 2 * s - avg[q] - avg[e] if adjust else s

        return [(val(q, a), val(q, b), val(q, c)) for q, a, b, c, _ in rows]

    raw, adjusted = values(train, False), values(train, True)
    test_raw, test_adj = values(test, False), values(test, True)

    def predictions(training, held):
        threshold = calibrate(training)
        return [outcome(*row, threshold) for row in held]

    return {
        "shuffled": chance(test, score, cut),
        "original_pixel_trial": tally(test_raw, cut),
        "background": count,
        "absolute": compare(raw, test_raw),
        "local": compare(adjusted, test_adj),
        "local_vs_absolute": transitions(
            predictions(raw, test_raw), predictions(adjusted, test_adj)
        ),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("gallery", type=Path)
    args = ap.parse_args()
    print(json.dumps(run(args.gallery), indent=2, allow_nan=False))
