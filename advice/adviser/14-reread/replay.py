"""Exploratory policy replay. Hold all archived row answers fixed."""

import argparse
import json
from pathlib import Path

from evaluate import distance, folds_data, records, score
from router import add_geometry, before
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler


def training(rows, xs, outcomes):
    # Ridge on standardized columns, alpha/n_train = 0.2.
    norm = StandardScaler()
    z = norm.fit_transform([xs[r.key] for r in rows])
    model = Ridge(alpha=0.2 * len(rows)).fit(z, [outcomes[r.key] for r in rows])
    return norm, model


def heldout(rows, xs, y):
    scores = {}
    for f in range(3):
        train = [r for r in rows if r.fold != f]
        norm, model = training(train, xs, y)
        test = [r for r in rows if r.fold == f]
        pred = model.predict(norm.transform([xs[r.key] for r in test]))
        scores.update({r.key: float(p) for r, p in zip(test, pred, strict=True)})
    return scores


def policies(rows, base):
    simple = {r.key: before(r.text) for r in rows}
    full = {}
    for r in rows:
        # Count disjoint groups relative to the strict text output.
        proxy = [len(base[r.key])] + [0] * 7 + [r.text[9]]
        full[r.key] = simple[r.key] + add_geometry(proxy, r.geom)[len(proxy) :]
    loss = {
        tuple(t["key"]): distance(score.words(t["ref"]), score.words(t["strict"]))
        for _, fold in folds_data()
        for t, _, _ in fold
    }
    gain = {r.key: loss[r.key] - r.errors for r in rows}
    assert (sum(loss.values()), sum(gain.values())) == (425, 107)
    ranks = {
        "length": {r.key: r.text[2] for r in rows},
        "changes": {r.key: r.text[14] for r in rows},
        "uncertainty": {r.key: r.text[20] for r in rows},
        "text": heldout(rows, simple, gain),
        "ink": heldout(rows, full, gain),
    }
    return ranks, gain


def select(group, rank, budget, cost):
    chosen = []
    for r in sorted(group, key=lambda r: (-rank[r.key] / cost[r.key], r.key)):
        if cost[r.key] <= budget:
            chosen.append(r)
            budget -= cost[r.key]
        if budget == 0:
            break
    return chosen


def replay(rows, rank, gain, cost, share):
    savings = []
    chosen = []
    for f in range(3):
        group = [r for r in rows if r.fold == f]
        budget = round(sum(cost[r.key] for r in group) * share)
        take = select(group, rank, budget, cost)
        chosen.extend(take)
        savings.append(sum(gain[r.key] for r in take))
    return {
        "rows": len(chosen),
        "pages": len({r.key[0] for r in chosen}),
        "words_presented": sum(r.text[2] for r in chosen),
        "rows_better": sum(gain[r.key] > 0 for r in chosen),
        "rows_worse": sum(gain[r.key] < 0 for r in chosen),
        "net_saved": sum(savings),
        "folds": savings,
        "errors_remaining": 425 - sum(savings),
    }


def experiment(rows):
    base = {
        tuple(t["key"]): score.words(t["strict"])
        for _, fold in folds_data()
        for t, _, _ in fold
    }
    ranks, gain = policies(rows, base)
    out = {}
    for unit in ["rows", "words"]:
        cost = {r.key: 1 if unit == "rows" else max(1, len(base[r.key])) for r in rows}
        table = {}
        for pct in [20, 33, 50, 75]:
            table[pct] = {
                k: replay(rows, v, gain, cost, pct / 100) for k, v in ranks.items()
            }
        out[unit] = table
    # A row's first pass may declare multiple changes. A row is eligible
    # only if it has at least one with a stated certainty at most the cutoff.
    out["thresholds"] = {}
    for k in [50, 60, 65, 70, 75, 80, 85, 90, 95, 99]:
        subset = [r for r in rows if r.text[19] and 100 - r.text[20] <= k]
        out["thresholds"][k] = replay(subset, ranks["text"], gain, cost, 1)
    out["all"] = replay(rows, ranks["text"], gain, cost, 1)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("geometry", type=Path)
    opt = ap.parse_args()
    print(
        json.dumps(
            experiment(list(records(json.loads(opt.geometry.read_text())))), indent=2
        )
    )
