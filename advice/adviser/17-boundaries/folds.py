"""Exploratory held-gallery checks using the project's page folds. Boundaries still use text."""

import argparse
import json
from pathlib import Path

import numpy as np


def compare(search, variants):
    with np.load(search) as src:
        keys = src["keys"]
        words = src["names"]
        old = src["x"]
    with np.load(variants) as src:
        if not np.array_equal(keys, src["keys"]):
            raise ValueError("key mismatch")
        _, _, full, remove = src["fs"]
    config = Path(__file__).resolve().parents[3] / "config/folds.json"
    fold = {
        p: r["fold"]
        for r in json.loads(config.read_text())["folds"]
        for p in r["pages"]
    }
    groups = np.array([fold[p] for p in keys[:, 0]])
    focus = np.all(keys == [22, 20, 10], axis=1)
    if focus.sum() != 1:
        raise ValueError("missing focus")
    _, labels = np.unique(words, return_inverse=True)
    names = ["original", "remove", "complete", "mean"]
    hits = {n: np.zeros((len(keys), 2), dtype=bool) for n in names}
    support = np.zeros(len(keys), dtype=int)
    for f in sorted(set(groups)):
        q = np.flatnonzero((groups == f) & ~focus)
        g = np.flatnonzero((groups != f) & ~focus)
        support[q] = np.bincount(labels[g], minlength=labels.max() + 1)[labels[q]]
        direct = old[q] @ old[g].T
        completed = full[q] @ full[g].T
        for n, s in zip(
            names,
            [direct, remove[q] @ remove[g].T, completed, (direct + completed) / 2],
            strict=True,
        ):
            for i, v in zip(q, s, strict=True):
                ranked = g[np.argsort(-v, kind="stable")]
                seen = set()
                for j in ranked:
                    seen.add(labels[j])
                    if labels[j] == labels[i]:
                        hits[n][i] = [len(seen) == 1, True]
                        break
                    if len(seen) >= 5:
                        break

    def report(mask):
        old = hits["original"][mask]
        ret = {"queries": int(mask.sum())}
        for n, m in hits.items():
            z = m[mask]
            ret[n] = {
                "hits": z.sum(axis=0).tolist(),
                "gains": (z & ~old).sum(axis=0).tolist(),
                "losses": (old & ~z).sum(axis=0).tolist(),
            }
        return ret

    return {
        "all": report(~focus),
        "none": report((support == 0) & ~focus),
        "one": report(support == 1),
        "multiple": report(support > 1),
        "by_fold": {
            str(f): report((groups == f) & ~focus) for f in sorted(set(groups))
        },
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("search", type=Path)
    ap.add_argument("variants", type=Path)
    args = ap.parse_args()
    print(json.dumps(compare(args.search, args.variants), indent=2))
