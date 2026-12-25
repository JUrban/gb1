"""Measure local register on indexed diagonals and replay the collision filter."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

import numpy as np

from evaluate49 import assess, ranking
from search49 import RESERVED, ROOT, archive, keep, metadata, offer, units

PAIR = ("für", "nicht")


def offset(bounds, target):
    x, y, u, v = bounds[target]
    others = sorted(
        (abs(a + c - x - u), i, (b + d) / 2, d - b)
        for i, (a, b, c, d) in bounds.items()
        if i != target and d - b >= 15
    )[:6]
    if len(others) < 2:
        return None
    return ((y + v) / 2 - median(h for _, _, h, _ in others)) / median(
        z for _, _, _, z in others
    )


def select(bounds, left, right):
    return max(
        (i for i, (x, _, u, _) in bounds.items() if 2 * left <= x + u < 2 * right),
        key=lambda i: (
            (bounds[i][2] - bounds[i][0]) * (bounds[i][3] - bounds[i][1]),
            -i,
        ),
        default=None,
    )


def dataset(census, *, training_only=False):
    pg = metadata()
    if training_only:
        pg = {p: f for p, f in pg.items() if f in (0, 1)}
    doubts = {
        (w["page"], w["line"], w["k"])
        for w in json.loads((ROOT / "config/label_doubts.json").read_text())["words"]
    }
    with np.load(census) as f:
        keys = f["keys"].tolist()
        if len(keys) != 50148 or {p for p, *_ in keys} != set(range(1, 126)) - RESERVED:
            raise ValueError("inventory")
        boxes = defaultdict(dict)
        for j, (p, r, t, _, *b) in enumerate(keys):
            if t == 1 and p in pg and keep((p, r)):
                boxes[p, r][j] = b
        found = defaultdict(list)
        count = Counter()
        with (ROOT / "transcription/occurrences.tsv").open() as fp:
            for w in csv.DictReader(fp, delimiter="\t"):
                p, r, i = (int(w[k]) for k in ("page", "line", "word"))
                if (
                    p not in pg
                    or not keep((p, r))
                    or w["alignment"] != "hand"
                    or w["norm"] not in PAIR
                ):
                    continue
                count["indexed"] += 1
                if (p, r, i) in doubts:
                    count["doubt"] += 1
                    continue
                x, _, u, _ = map(int, w["bbox"].split(","))
                j = select(boxes[p, r], x, u)
                if j is None:
                    count["no_component"] += 1
                else:
                    found[j].append(w["norm"])
        meta = []
        ids = []
        for j, labels in sorted(found.items()):
            if len(labels) != 1:
                count["duplicate"] += len(labels)
                continue
            p, r = keys[j][:2]
            b = boxes[p, r]
            x, y, u, v = b[j]
            h = offset(b, j)
            if h is None:
                count["too_few_neighbours"] += 1
                continue
            meta.append([pg[p], PAIR.index(labels[0]), h, v - y, (u - x) / (v - y)])
            ids.append(j)
        count["used"] = len(meta)
        if sum(count.values()) != 2 * count["indexed"]:
            raise ValueError("missing positions")
        return dict(count), np.array(meta), units(f["x"][ids].astype(float))


def classify(meta, vectors, train, test):
    y = meta[:, 1]
    tr = np.isin(meta[:, 0], train)
    q = np.isin(meta[:, 0], test)
    if (tr & q).any() or {0, 1} != set(y[tr]) or not q.any():
        raise ValueError("bad partition")
    methods = {}
    for name, j in (("local", 2), ("height", 3), ("aspect", 4)):
        centers = [meta[tr & (y == c), j].mean() for c in (0, 1)]
        methods[name] = np.argmin(np.abs(meta[q, j, None] - centers), axis=1)
    sim = vectors[q] @ vectors[tr].T
    methods["shape"] = y[tr][np.argmax(sim, axis=1)]
    return {
        k: np.array(
            [np.bincount(pred[y[q] == c].astype(int), minlength=2) for c in (0, 1)]
        )
        for k, pred in methods.items()
    }


def score(table):
    out = {}
    for tag, a in table.items():
        n = a.sum(axis=1)
        out[tag] = {
            "matrix": a.tolist(),
            "balanced": round(float(np.mean(a.diagonal() / n)), 5) if n.min() else None,
        }
    return out


def geometry(census):
    count, x, v = dataset(census)
    groups = set(range(5))
    primary = classify(x, v, [0, 1], [2, 3, 4])
    separate = [classify(x, v, [0, 1], [t]) for t in (2, 3, 4)]
    cv = [classify(x, v, sorted(groups - {f}), [f]) for f in sorted(groups)]
    if any(
        not np.array_equal(sum(tab[k] for tab in separate), primary[k]) for k in primary
    ):
        raise ValueError("inconsistent folds")
    return {
        "counts": count,
        "train_offsets": [
            round(float(np.mean(x[(x[:, 0] < 2) & (x[:, 1] == i), 2])), 4)
            for i in (0, 1)
        ],
        "check_offsets": [
            round(float(np.mean(x[(x[:, 0] >= 2) & (x[:, 1] == i), 2])), 4)
            for i in (0, 1)
        ],
        "primary": score(primary),
        "primary_by_fold": list(map(score, separate)),
        "rotating": score({k: sum(tab[k] for tab in cv) for k in primary}),
        "rotation_by_fold": list(map(score, cv)),
    }


def filtered(votes, a, b):
    seen = set(a) | set(b)
    veto = {w for w, other in zip(PAIR, PAIR[::-1], strict=True) if other in seen}
    return offer([v for v in votes if v["word"] not in veto], a, b)


def rerank(data, refs):
    rows = data["records"]
    by = {tuple(r["key"]): r for r in rows}
    results = {}
    for arm in ("ink", "control"):
        for r in rows:
            votes = r["votes"] if arm == "ink" else by[tuple(r["decoy"])]["votes"]
            for side in ("text", "image"):
                if r[arm][side] != offer(votes, r[side], r["sonnet"]):
                    raise ValueError("offer mismatch")
                r[arm][side] = filtered(votes, r[side], r["sonnet"])
        for side in ("text", "image"):
            q = ranking(rows, side, arm)
            results[side + "_" + arm] = {
                "top20": assess(q[:20], refs, side, arm),
                "all": assess(q, refs, side, arm),
            }
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("census", type=Path)
    ap.add_argument("frozen", type=Path)
    opt = ap.parse_args()
    _, refs = archive(scoring=True)
    data = json.loads(opt.frozen.read_text())
    print(
        json.dumps(
            {"geometry": geometry(opt.census), "filtered": rerank(data, refs)}, indent=2
        )
    )
