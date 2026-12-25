"""Donor-side interventions only. Keep questions, folds and agreement rule fixed."""

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np

from signs47 import FOCUS, distinct, gallery, loc, unanimous


def trim(order, keys, suspects):
    # Retain enough entries for three pages even after all planned exclusions.
    seen = set()
    for t, i in enumerate(order):
        if i not in suspects:
            seen.add(keys[i][0])
        if len(seen) == 3:
            return order[: t + 1].tolist()
    raise ValueError("insufficient gallery")


def predict(views, keys, labels, omit=()):
    names = []
    for rank in views:
        selected = distinct((j for j in rank if j not in omit), keys)
        names.append([labels[j] for j in selected])
    return unanimous(names)


def compare(keys, labels, before, after, skip):
    def summary(ids):
        def counts(pred):
            return {
                "agree": sum(pred[i] == labels[i] for i in ids),
                "disagree": sum(
                    pred[i] is not None and pred[i] != labels[i] for i in ids
                ),
                "abstain": sum(pred[i] is None for i in ids),
            }

        return {
            "n": len(ids),
            "before": counts(before),
            "after": counts(after),
            "gained": [
                loc(keys[i])
                for i in ids
                if before[i] != labels[i] and after[i] == labels[i]
            ],
            "lost": [
                loc(keys[i])
                for i in ids
                if before[i] == labels[i] and after[i] != labels[i]
            ],
            "new_disagreement": [
                loc(keys[i])
                for i in ids
                if before[i] != after[i] and after[i] not in (None, labels[i])
            ],
        }

    ids = [i for i, k in enumerate(keys) if k not in FOCUS and i not in skip]
    return {
        "all": summary(ids),
        "also": summary([i for i in ids if labels[i] == "also"]),
    }


def run(search, extra):
    keys, labels, folds, doubts, views, _ = gallery(search, extra)
    focus = tuple(keys.index(k) for k in FOCUS[:2])
    pairs = [
        (i, j)
        for i, j in combinations(
            [a for a, w in enumerate(labels) if w == "also" and keys[a] not in doubts],
            2,
        )
        if keys[i][0] == keys[j][0]
    ]
    suspects = set(focus)
    for pair in pairs:
        suspects.update(pair)
    groups = np.array([folds[k[0]] for k in keys])
    good = np.array([k not in doubts for k in keys])
    orders = [[] for _ in keys]
    for x in views:
        for fold in sorted(set(groups)):
            q = np.flatnonzero(groups == fold)
            g = np.flatnonzero((groups != fold) & good)
            sim = x[q] @ x[g].T / 2
            for i, s in zip(q, sim, strict=True):
                orders[i].append(trim(g[np.argsort(-s, kind="stable")], keys, suspects))
    base = [predict(rank, keys, labels) for rank in orders]

    def experiment(pair, relabel=False):
        new = list(labels)
        if relabel:
            for i in pair:
                new[i] = "also"
        after = [predict(rank, keys, new, () if relabel else pair) for rank in orders]
        return {
            "donors": [loc(keys[i]) for i in pair],
            **compare(keys, labels, base, after, pair),
        }

    return {
        "withhold": experiment(focus),
        "relabel": experiment(focus, True),
        "controls": [experiment(pair) for pair in pairs],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("search", type=Path)
    parser.add_argument("extra", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.search, args.extra), indent=2))
