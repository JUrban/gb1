"""Replay the proof experiment and matched controls on pages 49–51."""

import sys
from collections import defaultdict
from pathlib import Path
from random import Random

import numpy as np

from contrast135 import decode, partition

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "133-joint"))
from joint133 import compile_proofs, joint, terms
from reader133 import SCALE, inputs, logic132, oof
from score133 import metrics

KINDS = ("contrast", "repeat", "fixed", "singleton")


def readings():
    coords, labels, _ = logic132.read()
    skeleton = {k: s.upper() for k, s in labels.items()}
    slots, x, photos, graph = inputs(coords, skeleton)
    proofs = compile_proofs(skeleton, graph, slots)
    groups = partition(proofs, photos)
    peak = np.rint(SCALE * x[:, 1:].max(axis=1)).astype(np.int64)
    kinds = np.empty(len(slots), dtype=object)
    for g in groups:
        kinds[g.indices] = g.kind
    pred = {"few": joint(-np.ones_like(peak), proofs)}
    thresholds = {}
    for mode in ("local", "repeat", "away"):
        combined, alone, thresholds[mode] = decode(groups, peak, mode)
        if mode == "local":
            pred["independent"] = alone
        pred[mode] = combined
    # Only the evaluation and supervised comparison require the term labels.
    y = np.array([int(terms(labels[k])[side].islower()) for k, side in slots])
    pred["trained"] = joint(oof(x, y, photos), proofs)
    pred["targeted"] = np.where(kinds == "contrast", pred["local"], pred["trained"])
    return slots, skeleton, photos, proofs, groups, kinds, peak, thresholds, pred, y


def shuffles(slots, skeleton, photos, proofs, groups, peak, y, n=1000):
    pools = defaultdict(list)
    for i, (k, side) in enumerate(slots):
        f = skeleton[k]
        op = ">" if f[1] == ">" else f[0]
        pools[photos[i], op, side].append(i)
    rng = Random(135)
    out = []
    ids = np.ones(len(slots), dtype=bool)
    for _ in range(n):
        scores = peak.copy()
        for pool in pools.values():
            scores[pool] = peak[rng.sample(pool, len(pool))]
        pred = decode(groups, scores)[0]
        counts = metrics(pred, y, proofs, ids)
        out.append([counts["terms"], counts["proofs"]])
    return np.array(out)


def main():
    slots, skeleton, photos, proofs, groups, kinds, peak, thresholds, pred, y = (
        readings()
    )
    for photo in [*np.unique(photos), "all"]:
        ids = photos == photo if photo != "all" else np.ones(len(y), dtype=bool)
        print(
            photo,
            "sites",
            ids.sum(),
            "bars",
            y[ids].sum(),
            "groups/terms",
            {
                k: (
                    sum(g.kind == k and bool(ids[g.indices[0]]) for g in groups),
                    int((ids & (kinds == k)).sum()),
                )
                for k in KINDS
            },
        )
        print(
            "method, terms, expressions, proofs, bars found/added,",
            *KINDS,
            "(correct terms), contrast groups right",
        )
        for name, v in pred.items():
            counts = metrics(v, y, proofs, ids)
            print(
                name,
                *counts.values(),
                *(int(((v == y) & ids & (kinds == k)).sum()) for k in KINDS),
                sum(
                    int((v[g.indices] == y[g.indices]).all())
                    for g in groups
                    if g.kind == "contrast" and ids[g.indices[0]]
                ),
            )
        for old, new in [
            ("independent", "local"),
            ("trained", "targeted"),
            ("repeat", "local"),
        ]:
            changed = ids & (pred[old] != pred[new])
            print(
                old,
                "to",
                new,
                "fix/harm",
                (changed & (pred[new] == y)).sum(),
                (changed & (pred[old] == y)).sum(),
            )
    print("Thresholds by first address", *thresholds.keys())
    for k in thresholds["local"]:
        print(k, *(round(t[k] / SCALE, 6) for t in thresholds.values()))
    print(
        "Each contrast and each group with a local or trained error. Site, side, peak, reading, local, trained"
    )
    for g in groups:
        if g.kind == "contrast" or any(
            (pred[m][g.indices] != y[g.indices]).any() for m in ("trained", "local")
        ):
            print(
                g.kind,
                *[
                    f"{slots[i][0]}.{slots[i][1]} {peak[i] / SCALE:.4f} "
                    f"{y[i]}{pred['local'][i]}{pred['trained'][i]}"
                    for i in g.indices
                ],
            )
    null = shuffles(slots, skeleton, photos, proofs, groups, peak, y)
    full = metrics(pred["local"], y, proofs, np.ones(len(y), dtype=bool))
    print(
        "Shuffles, term and proof mean, maximum, at least real",
        null.mean(axis=0),
        null.max(axis=0),
        (null >= [full["terms"], full["proofs"]]).sum(axis=0),
    )


if __name__ == "__main__":
    main()
