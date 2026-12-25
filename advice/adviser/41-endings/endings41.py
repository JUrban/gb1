"""Cross-page two-alternative comparisons with spelling and fold exclusions."""

import argparse
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

import numpy as np

from marks41 import LETTERS, RESERVED, ROOT, pairs

METHODS = {
    "right": slice(0, 40),
    "left": slice(40, 80),
    "ratio": slice(80, 81),
    "size": slice(81, 83),
}
MOTIVE = ("eine", "eines")


def folds_of(pages):
    meta = json.loads((ROOT / "config/folds.json").read_text())
    ids = {p: r["fold"] for r in meta["folds"] for p in r["pages"]}
    if (
        set(meta["test_pages_excluded"]) != RESERVED
        or set(pages) & RESERVED
        or len(set(ids.values())) != 5
    ):
        raise ValueError("check folds")
    return [ids[p] for p in pages]


def menu(names, keys):
    idx = defaultdict(list)
    for i, (row, w) in enumerate(zip(keys, names, strict=True)):
        if row[3] >= 0:
            idx[w].append(i)
    return idx


def training(group, query, index, folds, drop):
    out = []
    for pair in group:
        if set(pair) & set(query):
            continue
        base, extended = [[i for i in index[w] if folds[i] not in drop] for w in pair]
        if base and extended:
            out.append((base, extended))
    return out


def direction(x, groups):
    # Identical standardisation on fitting and scoring sides. The centre cancels.
    if len(groups) < 2:
        return None
    ids = sorted({i for g in groups for side in g for i in side})
    var = x[ids].var(axis=0)
    delta = np.mean([x[b].mean(axis=0) - x[a].mean(axis=0) for a, b in groups], axis=0)
    weight = np.divide(delta, var, out=np.zeros_like(delta), where=var > 1e-20)
    weight[80] = 1  # fixed terminal ratio as in kit 39
    return weight


def value(d, weight):
    return {k: float(d[s] @ weight[s]) for k, s in METHODS.items()}


def compare(group, pair, index, pages, folds, x):
    lo, hi = [index[w] for w in pair]
    sets = defaultdict(list)
    for i, j in product(lo, hi):
        if pages[i] != pages[j]:
            sets[tuple(sorted({folds[i], folds[j]}))].append((i, j))
    score = Counter()
    tied = Counter()
    n = 0
    supports = []
    unscored = 0
    for drop, ids in sorted(sets.items()):
        g = training(group, pair, index, folds, drop)
        supports.append(len(g))
        w = direction(x, g)
        if w is None:
            unscored += len(ids)
            continue
        for i, j in ids:
            n += 1
            for name, z in value(x[j] - x[i], w).items():
                tie = abs(z) < 1e-10
                score[name] += 0.5 if tie else float(z > 0)
                tied[name] += int(tie)
    return {
        "base": len(lo),
        "extended": len(hi),
        "scored": n,
        "skipped": unscored,
        "min_train": min(supports, default=None),
        "max_train": max(supports, default=None),
        "score": dict(score),
        "tied": dict(tied),
    }


def summarize(rows):
    scored = [v for v in rows if v["scored"]]
    n = sum(v["scored"] for v in scored)
    sizes = Counter(min(v["base"], v["extended"]) for v in rows)
    out = {
        "pairs": len(rows),
        "min_side": {str(k): v for k, v in sorted(sizes.items())},
        "either_missing": sizes[0],
        "only_same_page": sum(
            bool(min(v["base"], v["extended"])) and not (v["scored"] + v["skipped"])
            for v in rows
        ),
        "scored_pairs": len(scored),
        "comparisons": n,
        "too_little_training": sum(v["skipped"] for v in rows),
    }
    if n:
        out["train_range"] = [
            min(v["min_train"] for v in scored),
            max(v["max_train"] for v in scored),
        ]
        for name in METHODS:
            pts = [v["score"][name] / v["scored"] for v in scored]
            out[name] = {
                "macro": round(sum(pts) / len(pts), 5),
                "weighted": round(sum(v["score"][name] for v in scored) / n, 5),
                "wins": sum(a > 0.5 for a in pts),
                "even": sum(a == 0.5 for a in pts),
                "losses": sum(a < 0.5 for a in pts),
                "ties": sum(v["tied"][name] for v in scored),
            }
        diff = [v["score"]["right"] - v["score"]["left"] for v in scored]
        out["right_vs_left"] = [
            sum(d > 0 for d in diff),
            sum(d == 0 for d in diff),
            sum(d < 0 for d in diff),
        ]
    return out


def run(cache):
    with np.load(cache) as a:
        keys, names, x = a["keys"].tolist(), a["names"].tolist(), a["x"]
    if (
        x.shape != (len(keys), 83)
        or not np.isfinite(x).all()
        or any(q[:3] == [22, 20, 10] for q in keys)
    ):
        raise ValueError("check cache")
    pages = [q[0] for q in keys]
    folds = folds_of(pages)
    ind = menu(names, keys)
    cc = [(p, r, c) for p, r, j, c in keys if c >= 0]
    out = {
        "requested": len(keys),
        "selected": len(cc),
        "unique": len(set(cc)),
        "pages": len(set(pages)),
    }
    lines = [
        "letter\tbase\textended\tbase_n\textended_n\tmin_train\tmax_train\tscored\tskipped\t"
        + "\t".join(METHODS)
    ]
    for letter in LETTERS:
        group = pairs(names, letter)
        data = {p: compare(group, p, ind, pages, folds, x) for p in group}
        for pair, v in data.items():
            row = [
                letter,
                *pair,
                *[
                    v[k]
                    for k in (
                        "base",
                        "extended",
                        "min_train",
                        "max_train",
                        "scored",
                        "skipped",
                    )
                ],
            ]
            row += [
                round(v["score"][method] / v["scored"], 6) if v["scored"] else None
                for method in METHODS
            ]
            lines.append("\t".join(str(a) if a is not None else "-" for a in row))
        out[letter] = {
            "all": summarize(list(data.values())),
            "long": summarize([v for (a, b), v in data.items() if len(a) >= 5]),
        }
        if letter == "s":
            others = [p for p in group if p != MOTIVE]
            tmp = {p: compare(others, p, ind, pages, folds, x) for p in others}
            out[letter]["without_eines"] = summarize(list(tmp.values()))
            out[letter]["long_without_eines"] = summarize(
                [v for (a, b), v in tmp.items() if len(a) >= 5]
            )
    return out, "\n".join(lines) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--details", type=Path)
    args = p.parse_args()
    results, tab = run(args.cache)
    if args.details:
        args.details.write_text(tab)
    print(json.dumps(results, indent=2))
