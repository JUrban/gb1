"""Evaluation only. Never pass the gallery targets or the archive to the proposal generator."""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from families import best, familiar, fit, novel

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "13-choices"))
from compare import folds_data, score


def read(search, extra):
    with np.load(search) as f:
        keys, words = f["keys"], f["names"]
    with np.load(extra) as f:
        if not np.array_equal(keys, f["keys"]):
            raise ValueError("key mismatch")
        x = f["fs"][2]
    data = json.loads((ROOT / "config/folds.json").read_text())
    fold = {p: r["fold"] for r in data["folds"] for p in r["pages"]}
    if set(keys[:, 0]) & set(data["test_pages_excluded"]):
        raise ValueError("reserved page")
    keep = ~(keys == [22, 20, 10]).all(axis=1)
    groups = np.array([fold[p] for p in keys[:, 0]])
    return keys[keep], words[keep], x[keep], groups[keep]


def archive(keys, words, groups):
    by = defaultdict(list)
    for i, k in enumerate(keys):
        by[tuple(k[:2])].append(i)
    reg = {}
    omitted = 0
    for fold, rows in folds_data():
        for r, l, _ in rows:
            ref = score.words(r["ref"])
            ids = by[tuple(r["key"])]
            if ref != [words[i] for i in ids]:
                omitted += len(ref)
                continue
            pool = set().union(
                *(
                    score.words(s)
                    for s in [
                        r["first"],
                        r["strict"],
                        r["best"],
                        l["strict"],
                        l["best"],
                    ]
                )
            )
            for i in ids:
                if i in reg or groups[i] != fold:
                    raise ValueError("archive key mismatch")
                reg[i] = bool(words[i] not in pool)
    return reg, omitted


def place(w, seq):
    return next((j + 1 for j, t in enumerate(seq) if w == t), None)


def run(data):
    _keys, words, x, groups = data
    rows = []
    for fold in sorted(set(groups)):
        q = np.flatnonzero(groups == fold)
        g = np.flatnonzero(groups != fold)
        bank = fit(words[g], x[g])
        top = bank["vocab"][best(familiar(x[q], bank), 6)]
        menus = {
            name: bank["novel"][best(novel(x[q], bank, a), 20)]
            for name, a in [("plain", 0.0), ("forward", 0.5), ("reverse", -0.5)]
        }
        for j, i in enumerate(q):
            w = words[i]
            related = bank["peers"].get(w, set())
            near = [z for z in top[j] if z != w][:5]
            rows.append(
                dict(
                    index=int(i),
                    fold=int(fold),
                    word=w,
                    known=w in bank["by"],
                    familiar=place(w, top[j][:5]),
                    reachable=bool(related),
                    donor=next(
                        (k + 1 for k, t in enumerate(near) if t in related), None
                    ),
                    **{name: place(w, seq[j]) for name, seq in menus.items()},
                )
            )
    return rows


def metrics(rows):
    missing = [r for r in rows if not r["known"]]

    def hits(rs, key, ns):
        return [sum((r[key] or 999) <= n for r in rs) for n in ns]

    def reach(rs):
        return [len(rs), sum(r["reachable"] for r in rs), *hits(rs, "donor", [1, 5])]

    return dict(
        familiar=hits(rows, "familiar", [1, 4, 5]),
        all_donors=reach(rows),
        absent=reach(missing),
        **{k: hits(missing, k, [1, 5, 20]) for k in ["plain", "forward", "reverse"]},
    )


def report(rows, data):
    keys, words, _, groups = data
    reg, dropped = archive(keys, words, groups)
    missing = [r for r in rows if reg.get(r["index"])]

    def examples(a):
        return [list(map(int, keys[r["index"]])) for r in a]

    return {
        "total": metrics(rows),
        "fold": {
            str(f): metrics([r for r in rows if r["fold"] == f])
            for f in sorted(set(groups))
        },
        "archive": {
            "registered": len(reg),
            "dropped": dropped,
            "absent_from_row": metrics(missing),
            "hits": examples(r for r in missing if (r["forward"] or 999) <= 5),
        },
        "paired": {
            n: examples(r for r in rows if (r[s] or 999) <= 5 < (r[t] or 999))
            for n, s, t in [
                ("wins", "forward", "plain"),
                ("losses", "plain", "forward"),
            ]
        },
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("search")
    ap.add_argument("extra")
    args = ap.parse_args()
    data = read(args.search, args.extra)
    print(json.dumps(report(run(data), data), indent=2))
