"""A spelling-blind vote over pages and a targeted check of three indexed 'sowie'."""

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
TEST = {25, 45, 64, 85, 91, 113}
OUT = TEST | {30, 53, 89, 118, 58, 59, 90}
FOCUS = [(10, 8, 0), (10, 17, 0), (41, 13, 0)]
VIEWS = ["remove", "original", "complete"]


def loc(k):
    return ".".join(str(x) for x in k)


def gallery(search, extra):
    config = json.loads((ROOT / "config/folds.json").read_text())
    if set(config["test_pages_excluded"]) != TEST:
        raise ValueError("reserved pages changed")
    folds = {p: r["fold"] for r in config["folds"] for p in r["pages"]}
    doubts = {
        (d["page"], d["line"], d["k"])
        for d in json.loads((ROOT / "config/label_doubts.json").read_text())["words"]
    }
    with np.load(search) as a, np.load(extra) as b:
        keys = a["keys"]
        if not np.array_equal(keys, b["keys"]) or TEST.intersection(keys[:, 0]):
            raise ValueError("wrong gallery")
        ids = np.flatnonzero(~np.isin(keys[:, 0], list(OUT)))
        keys = [tuple(k) for k in keys[ids].tolist()]
        labels = a["names"][ids].tolist()
        if (
            len(set(keys)) != len(keys)
            or [k for k, w in zip(keys, labels, strict=True) if w == "sowie"] != FOCUS
        ):
            raise ValueError("check occurrence index")
        _, _, full, removed = b["fs"][:, ids]
        views = [removed, a["x"][ids], full]
        missing = b["missing"][[3, 2]][:, ids]
    for x in views:
        if not np.allclose((x * x).sum(axis=1), 2, atol=1e-5):
            raise ValueError("unexpected feature scale")
    return keys, labels, folds, doubts, views, missing


def distinct(ranked, keys, n=3):
    seen = set()
    best = []
    for j in ranked:
        if keys[j][0] in seen:
            continue
        best.append(int(j))
        seen.add(keys[j][0])
        if len(best) == n:
            break
    return best


def unanimous(votes):
    words = {word for row in votes for word in row}
    if len(votes) == 3 and all(len(row) == 3 for row in votes) and len(words) == 1:
        return words.pop()


def score(search, extra):
    keys, labels, folds, doubts, views, missing = gallery(search, extra)
    focus = [keys.index(k) for k in FOCUS]
    controls = [
        i for i, w in enumerate(labels) if w == "also" and keys[i] not in doubts
    ]
    groups = np.array([folds[k[0]] for k in keys])
    good = np.array([k not in doubts for k in keys])
    votes = [[] for _ in keys]
    cases = {loc(k): {} for k in FOCUS}
    scores = {}
    counters = Counter()
    for name, x in zip(VIEWS, views, strict=True):
        means = {}
        for f in sorted(set(groups)):
            q = np.flatnonzero(groups == f)
            pool = np.flatnonzero((groups != f) & good)
            sim = x[q] @ x[pool].T / 2
            for i, row in zip(q, sim, strict=True):
                order = np.argsort(-row, kind="stable")
                rank = pool[order]
                top = distinct(rank, keys)
                votes[i].append([labels[j] for j in top])
                if i not in focus and i not in controls:
                    continue
                lookup = dict(zip(rank, row[order], strict=True))

                def describe(w, rank=rank, lookup=lookup):
                    group = distinct((j for j in rank if labels[j] == w), keys)
                    if not group:
                        raise ValueError(f"missing donor class {w}")
                    return group, float(
                        np.mean([lookup[j] for j in group], dtype=np.float64)
                    )

                alsos, means[i] = describe("also")
                if len(alsos) != 3:
                    raise ValueError("insufficient also pages")
                if i in focus:

                    def info(j, lookup=lookup):
                        return [loc(keys[j]), labels[j], round(float(lookup[j]), 6)]

                    cases[loc(keys[i])][name] = {
                        "best_three_pages": [info(j) for j in top],
                        "also": [info(j) for j in alsos],
                        "also_mean": round(means[i], 6),
                        "other_means": {
                            w: round(describe(w)[1], 6) for w in ["so", "wie"]
                        },
                        "available_sowie": [
                            info(j) for j in rank if labels[j] == "sowie"
                        ],
                    }
        base = [means[i] for i in controls]
        for i in focus:
            cases[loc(keys[i])][name]["controls_at_or_below"] = sum(
                s <= means[i] for s in base
            )
        scores[name] = {
            "also_min_q25_median_max": np.quantile(base, [0, 0.25, 0.5, 1])
            .round(6)
            .tolist(),
            "also_controls": len(base),
            "pair_08_17_08_41_17_41": [
                round(float(x[i] @ x[j] / 2), 6)
                for i, j in [
                    (focus[0], focus[1]),
                    (focus[0], focus[2]),
                    (focus[1], focus[2]),
                ]
            ],
        }
    flags = []
    for i, trial in enumerate(votes):
        answer = unanimous(trial)
        counters["queries"] += 1
        if i in focus:
            cases[loc(keys[i])]["unanimous"] = answer
        if answer is None:
            continue
        counters["unanimous"] += 1
        if labels[i] == answer:
            counters["agree"] += 1
        else:
            counters["flagged"] += 1
            flags.append([loc(keys[i]), labels[i], answer])
            if not good[i]:
                counters["already_doubted"] += 1
    ctr = Counter(unanimous(votes[i]) or "abstain" for i in controls)
    return {
        "cases": cases,
        "comparisons": scores,
        "counts": dict(counters),
        "unanimous_on_also": dict(ctr),
        "fallback_remove_complete": missing.sum(axis=1).tolist(),
        "focus_fallback": missing[:, focus].tolist(),
    }, flags


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("search", type=Path)
    parser.add_argument("extra", type=Path)
    parser.add_argument(
        "--flags",
        action="store_true",
        help="Print review candidates only, for private inspection",
    )
    args = parser.parse_args()
    report, flags = score(args.search, args.extra)
    print(json.dumps(flags if args.flags else report, indent=2, ensure_ascii=False))
