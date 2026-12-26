"""Cross-fitted pairwise order probabilities and minimum expected loss interleaving."""

import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from geometry71 import folds, locations, plain
from score71 import KNOWN, crossings, distance, key, lexical, material, target, validate


def merge(prob):
    """Cost relative to physical order. Appending upper i after j lower words
    reverses those j comparisons at incremental cost sum(1 - 2p)."""
    n, m = prob.shape
    inc = (1 - 2 * prob).cumsum(axis=1)
    cost = np.zeros((n + 1, m + 1))
    last_upper = np.zeros_like(cost, dtype=bool)
    for i, j in product(range(1, n + 1), range(1, m + 1)):
        a = cost[i - 1, j] + inc[i - 1, j - 1]
        b = cost[i, j - 1]
        cost[i, j] = min(a, b)
        last_upper[i, j] = a < b
    out = []
    while n or m:
        if not m or last_upper[n, m]:
            n -= 1
            out.append((0, n))
        else:
            m -= 1
            out.append((1, m))
    return out[::-1]


@dataclass
class Profile:
    mass: np.ndarray
    w: np.ndarray
    y: np.ndarray

    def center(self, x=None, scale=0):
        use = self.mass > 0
        if x is not None:
            use &= abs(np.arange(len(use)) - x) <= scale
        return self.y[use].sum() / self.w[use].sum()


def features(profile, n, m, height):
    if not profile or min(n, m) == 0:
        return None
    a, b, s = profile
    ax, bx = locations(a.mass, n, s), locations(b.mass, m, s)
    shared = np.count_nonzero((a.mass > 0) & (b.mass > 0)) / min(
        np.count_nonzero(a.mass), np.count_nonzero(b.mass)
    )
    scale = s / 2
    design = []
    for i, j in product(range(n), range(m)):
        x, z = ax[i], bx[j]
        dx = (x - z) / scale
        f = [
            x / scale,
            z / scale,
            dx,
            abs(dx),
            int(dx > 0),
            shared,
            n,
            m,
            (i + 0.5) / n,
            (j + 0.5) / m,
        ]
        if height:
            dy = (b.center(z, scale) - a.center(x, scale)) / scale
            dc = (b.center() - a.center()) / scale
            f.extend([dc, abs(dc), dy, abs(dy), abs(dy - dc)])
        design.append(f)
    return np.array(design)


def source(data, p, i):
    if i not in data[f"{p}.pairs"]:
        return None
    upper, lower = [
        Profile(data[k], data[k + ".w"], data[k + ".y"])
        for k in (f"{p}.{i}", f"{p}.{i + 1}")
    ]
    if not (upper.mass.any() and lower.mass.any()):
        return None
    return upper, lower, int(data[f"{p}.scale"])


@dataclass
class Boundary:
    page: int
    line: int
    fold: int
    profile: tuple | None
    n: int
    m: int
    gold: set
    readings: dict
    ref: list

    @property
    def tag(self):
        return f"{self.page}.{self.line:02}"


def samples(data):
    blocks, panel, refs = material()
    keys = {p: key(p, blocks[p]) for p in folds()}
    validate(panel, refs, keys)
    for p, fold in sorted(folds().items()):
        if p in KNOWN:
            continue
        k = keys[p]
        for i in sorted(k):
            if i + 1 not in k:
                continue
            a, b = k[i][0], k[i + 1][0]
            versions, ref = {}, []
            if (p, i) in panel and (p, i + 1) in panel:
                rr = [panel[p, i], panel[p, i + 1]]
                versions = {
                    name: [lexical(getattr(r, name)) for r in rr]
                    for name in ("first", "text", "final")
                }
                links = [
                    (index, w)
                    for row, r in zip((a, b), rr)
                    for index, w in zip(row, lexical(refs[r.address]), strict=True)
                ]
                ref = [w for _, w in sorted(links)]
            yield Boundary(
                p,
                i,
                fold,
                source(data, p, i),
                len(a),
                len(b),
                target(a, b),
                versions,
                ref,
            )


def fit(train, height):
    inputs, labels = [], []
    for e in train:
        x = features(e.profile, e.n, e.m, height)
        if x is not None:
            inputs.extend(x)
            labels.extend(int(ij in e.gold) for ij in product(range(e.n), range(e.m)))
    model = make_pipeline(
        StandardScaler(), LogisticRegression(C=0.1, max_iter=1000, tol=1e-8)
    )
    return model.fit(inputs, labels)


def choose(model, profile, n, m, height):
    x = features(profile, n, m, height)
    if x is None:
        return plain(n, m)
    p = model.predict_proba(x)[:, 1].reshape(n, m)
    return merge(p)


def evaluate(rows, height):
    moves = {}
    byfold = defaultdict(Counter)
    bypage = Counter()
    replay = defaultdict(Counter)
    changed = defaultdict(dict)
    for f in sorted({r.fold for r in rows}):
        train = [r for r in rows if r.fold != f]
        test = [r for r in rows if r.fold == f]
        assert not {r.page for r in train} & {r.page for r in test}
        model = fit(train, height)
        for e in test:
            order = choose(model, e.profile, e.n, e.m, height)
            pred = crossings(order)
            old, new = len(e.gold), len(e.gold ^ pred)
            byfold[f].update(
                boundaries=1,
                physical=old,
                learned=new,
                moves=int(bool(pred)),
                exact_fixes=int(bool(pred) and e.gold == pred),
                damaged_ordinary=int(bool(pred) and not e.gold),
                improved=int(new < old),
                worsened=int(new > old),
            )
            bypage[e.page] += old - new
            if pred:
                moves[e.tag] = [old, new]
            for name, version in e.readings.items():
                n, m = map(len, version)
                original = plain(n, m)
                proposed = choose(model, e.profile, n, m, height)
                v, w = [
                    distance(e.ref, [version[s][j] for s, j in path])
                    for path in (original, proposed)
                ]
                replay[name].update(
                    boundaries=1,
                    physical=v,
                    learned=w,
                    moves=int(proposed != original),
                    improved=int(w < v),
                    worsened=int(w > v),
                )
                if proposed != original:
                    changed[e.tag][name] = [v, w]
    total = Counter()
    for counts in byfold.values():
        total.update(counts)
    gain = sum(bypage.values())
    return {
        "counts": total,
        "by_fold": byfold,
        "moves": moves,
        "replay": replay,
        "replay_moves": changed,
        "pages_better": sum(d > 0 for d in bypage.values()),
        "pages_worse": sum(d < 0 for d in bypage.values()),
        "omit_one_net": [gain - max(bypage.values()), gain - min(bypage.values())],
    }


if __name__ == "__main__":
    with np.load(sys.argv[1], allow_pickle=False) as archive:
        rows = list(samples(archive))
    print(
        json.dumps(
            {k: evaluate(rows, h) for k, h in [("x", False), ("xy", True)]},
            indent=2,
            sort_keys=True,
        )
    )
