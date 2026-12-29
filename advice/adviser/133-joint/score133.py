"""Reconstruct every bar from the other photograph. Diagnostics are printed only."""

import json
from collections import Counter, defaultdict
from random import Random

import numpy as np

from joint133 import compile_proofs, joint, terms
from reader133 import inputs, logic132, oof


def metrics(reading, y, proofs, ids):
    # Positions come in left/right pairs. Each proof is entirely on one photograph.
    ok = reading == y
    exact = sum(int(ok[p.idx].all()) for p in proofs if ids[p.idx[0]])
    return {
        "terms": int(ok[ids].sum()),
        "expressions": int(ok[ids].reshape(-1, 2).all(axis=1).sum()),
        "proofs": exact,
        "bars_found": int(((reading == 1) & (y == 1) & ids).sum()),
        "bars_added": int(((reading == 1) & (y == 0) & ids).sum()),
    }


def shuffle(scores, slots, photos, skeleton, y, proofs, full):
    pools = defaultdict(list)
    for i, (k, side) in enumerate(slots):
        s = skeleton[k]
        op = ">" if s[1] == ">" else s[0]
        pools[photos[i], op, side].append(i)
    rng = Random(133)
    ids = np.ones(len(y), dtype=bool)
    result = defaultdict(list)
    for _ in range(1000):
        scrambled = scores.copy()
        for pool in pools.values():
            scrambled[pool] = scores[rng.sample(pool, len(pool))]
        for kind, pred in (
            ("independent", scrambled > 0),
            ("joint", joint(scrambled, proofs)),
        ):
            for name, value in metrics(pred, y, proofs, ids).items():
                if name in ("terms", "proofs"):
                    result[kind, name].append(value)
    return {
        kind + "_" + name: {
            "mean": float(np.mean(data)),
            "at_least_real": int(sum(n >= full[kind][name] for n in data)),
        }
        for (kind, name), data in result.items()
    }


def evaluate():
    coords, labels, _ = logic132.read()
    skeleton = {k: s.upper() for k, s in labels.items()}
    slots, x, photos, graph = inputs(coords, skeleton)
    proofs = compile_proofs(skeleton, graph, slots)
    y = np.array([int(terms(labels[k])[side].islower()) for k, side in slots])
    scores = oof(x, y, photos)
    prior = oof(x[:, :1], y, photos)
    visual = (scores > 0).astype(int)
    linked = joint(scores, proofs)
    results = {}
    for photo in [*np.unique(photos), "all"]:
        idx = photos == photo if photo != "all" else np.ones(len(y), dtype=bool)
        changes = idx & (visual != linked)
        results[str(photo)] = {
            "denominators": [
                int(idx.sum()),
                int(idx.sum() // 2),
                sum(int(idx[p.idx[0]]) for p in proofs),
            ],
            "true_bars": int(y[idx].sum()),
            "prior": metrics(prior > 0, y, proofs, idx),
            "prior_joint": metrics(joint(prior, proofs), y, proofs, idx),
            "independent": metrics(visual, y, proofs, idx),
            "joint": metrics(linked, y, proofs, idx),
            "fixes": int(((linked == y) & changes).sum()),
            "harms": int(((linked != y) & changes).sum()),
        }
    results["option_counts"] = dict(Counter(len(p.options) for p in proofs))
    results["shuffles"] = shuffle(
        scores, slots, photos, skeleton, y, proofs, results["all"]
    )
    results["changed_or_wrong"] = [
        [
            k,
            side,
            round(int(scores[i]) / 1e6, 3),
            int(y[i]),
            int(visual[i]),
            int(linked[i]),
        ]
        for i, (k, side) in enumerate(slots)
        if visual[i] != y[i] or linked[i] != y[i]
    ]
    return results


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
