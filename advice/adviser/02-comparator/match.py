"""Re-rank a fixed top ten. The ranker never consumes the query spelling."""

import json
from pathlib import Path

import numpy as np
from scipy.linalg import solve
from scipy.optimize import minimize
from scipy.special import logsumexp

from sheets import sheet_data


def load(repo):
    rows, desc = sheet_data(repo)
    u, s, p, g = desc
    return {
        "words": np.array([r[0] for r in rows]),
        "bare": np.array([r[0] == r[2] for r in rows]),
        "page": np.array([r[1] for r in rows]),
        "unit": u,
        "size": s,
        "pos": p,
        "geometry": g,
    }


def ten(d, y, page, train, query):
    """Closest exemplar per type outside the query page, ten best types."""
    a = d[query[:, None], train].copy()
    a[page[query, None] == page[train]] = np.inf
    ids = np.empty((len(query), 10), int)
    for k in range(10):
        w = a.argmin(axis=1)
        assert np.isfinite(a[np.arange(len(query)), w]).all()
        ids[:, k] = train[w]
        a[y[train[w], None] == y[train]] = np.inf
    return ids


def pair_features(data, q, ids):
    """Class-independent comparison of two ink samples. No text or frequency."""
    v = []
    for key in ["unit", "size", "pos"]:
        x = data[key]
        diff = x[q, None, :] - x[ids]
        # Hellinger distances per region for ink density and orientation channels.
        a = (diff**2).reshape(len(q), ids.shape[1], 7, 2, 5, 4, 4).sum(axis=(4, 6))
        b = np.concatenate(
            [a[:, :, :1], a[:, :, 1:].sum(axis=2, keepdims=True)], axis=2
        )
        v += [b.sum((3, 4)), b.reshape(*ids.shape, -1)]
    g = data["geometry"]
    v.append(np.abs(g[q, None] - g[ids]))
    return np.concatenate(v, -1)


def fit(x, ok, penalty=30.0):
    """Conditional logit with a ridge penalty, one choice per query with support."""
    has = ok.any(1)
    x = x[has]
    ok = ok[has]
    assert (ok.sum(1) == 1).all()
    scale = x.std(axis=(0, 1)) + 1e-6
    x = x / scale
    x -= x.mean(1, keepdims=True)

    def objective(w):
        s = x @ w
        z = logsumexp(s, axis=1)
        loss = z.sum() - s[ok].sum() + 0.5 * penalty * (w @ w)
        g = np.einsum("ij,ijk->k", np.exp(s - z[:, None]) - ok, x) + penalty * w
        return loss, g

    res = minimize(objective, np.zeros(x.shape[-1]), jac=True, method="L-BFGS-B")
    if not res.success:
        raise RuntimeError(res.message)
    return res.x / scale


def ridge(dbb, dqb, labels, t=0.48, reg=0.01):
    """One-hot kernel ridge. labels has one row per bank example."""
    K = np.exp(-dbb / t)
    K[np.diag_indices_from(K)] += reg
    return np.exp(-dqb / t) @ solve(K, labels, assume_a="pos")


def run(data):
    page = data["page"].astype(int)
    folds = (page - 1) // 25
    names, y = np.unique(data["words"], return_inverse=True)
    X = np.concatenate([data["unit"], data["size"]], axis=1) / np.sqrt(2)
    d = np.maximum(0.0, 1 - X @ X.T)
    labels = np.eye(len(names))[y]
    base = np.zeros(len(y), int)
    pred = {
        k: np.zeros(len(y), int)
        for k in [
            "fixed3",
            "global",
            "regional",
            "pair",
            "unseen_for_fit",
            "ridge",
            "agree",
        ]
    }
    n = np.zeros(len(y), int)
    eligible = np.zeros(len(y), bool)
    for f in range(5):
        tr, q = np.where(folds != f)[0], np.where(folds == f)[0]
        ids = ten(d, y, page, tr, q)
        cand = y[ids]
        train_ids = ten(d, y, page, tr, tr)
        train_x = pair_features(data, tr, train_ids)
        has = y[train_ids] == y[tr, None]
        test_x = pair_features(data, q, ids)
        # 18 features per view: total density and orientation distances, then 2 x 8 regions.
        global_idx = [0, 1, 18, 19, 36, 37]
        vfixed = -test_x[:, :, global_idx].sum(2)
        pred["fixed3"][q] = cand[np.arange(len(q)), vfixed.argmax(1)]
        for label, idx in [("global", global_idx), ("regional", list(range(54)))]:
            v0 = test_x[:, :, idx] @ fit(train_x[:, :, idx], has)
            pred[label][q] = cand[np.arange(len(q)), v0.argmax(1)]
        # Exclude an entire group of spellings from learning the shared comparison rule.
        # Those spellings are still available at retrieval time in the off-block gallery.
        for group in range(5):
            support = tr[y[tr] % 5 != group]
            sub = ten(d, y, page, support, support)
            subset = y[q] % 5 == group
            extra = fit(pair_features(data, support, sub), y[sub] == y[support, None])
            pred["unseen_for_fit"][q[subset]] = cand[subset][
                np.arange(subset.sum()), (test_x[subset] @ extra).argmax(1)
            ]
        w = fit(train_x, has)
        v = test_x @ w
        base[q] = cand[:, 0]
        pred["pair"][q] = cand[np.arange(len(q)), v.argmax(1)]
        allcores = ridge(d[tr[:, None], tr], d[q[:, None], tr], labels[tr])
        rr = np.take_along_axis(allcores, cand, axis=1)
        pred["ridge"][q] = cand[np.arange(len(q)), rr.argmax(1)]
        pred["agree"][q] = np.where(
            pred["ridge"][q] == pred["pair"][q], pred["pair"][q], base[q]
        )
        eligible[q] = (cand == y[q, None]).any(1)
        n[q] = np.bincount(y[tr], minlength=len(names))[y[q]]

    def evaluate(mask):
        correct = base == y
        out = {
            "queries": int(mask.sum()),
            "in_ten": int(eligible[mask].sum()),
            "base": int(correct[mask].sum()),
        }
        for name, p in pred.items():
            right = p == y
            out[name] = {
                "correct": int(right[mask].sum()),
                "fixed": int(sum(mask & right & ~correct)),
                "spoiled": int(sum(mask & ~right & correct)),
                "other_wrong": int(sum(mask & ~right & ~correct & (base != p))),
            }
        return out

    return {
        "all": evaluate(n >= 0),
        "bare_queries": evaluate(data["bare"]),
        "unavailable": evaluate(n == 0),
        "one_two": evaluate((n == 1) | (n == 2)),
        "three_plus": evaluate(n >= 3),
        "folds": [evaluate(folds == i) for i in range(5)],
    }


if __name__ == "__main__":
    import sys

    print(json.dumps(run(load(Path(sys.argv[1]))), indent=2))
