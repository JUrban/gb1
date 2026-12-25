"""Exploratory test for a reusable visual feature for final -(e)n.
Leave an entire form pair out. A descriptive experiment on selected crops.
"""

import json
from collections import defaultdict
from itertools import product

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

from probe import ROOT, SKIP, features, rate, tsv

FAMILIES = [
    ("formel", "formeln"),
    ("regel", "regeln"),
    ("beziehung", "beziehungen"),
    ("menge", "mengen"),
    ("variable", "variablen"),
    ("zahl", "zahlen"),
    ("wahrheitsfunktion", "wahrheitsfunktionen"),
]


def descriptor(cell):
    # Ink-density histogram at right edge, vertically relative to local ink centroid.
    ink = np.maximum(0, (255.0 - cell.astype(float)) / 255.0 - 0.12)
    y, x = np.indices(ink.shape).astype(float)
    edge = np.searchsorted(np.cumsum(ink.sum(axis=0)), 0.99 * ink.sum())
    dx = edge - x
    local = (dx >= -3) & (dx < 37)
    yy = y - (y[local] * ink[local]).sum() / ink[local].sum()
    h, _, _ = np.histogram2d(
        yy[local], dx[local], range=[(-27, 27), (-3, 37)], bins=(18, 14), weights=ink[local]
    )
    h = np.sqrt(gaussian_filter(h, 0.7)).ravel()
    return h / np.linalg.norm(h)


def samples():
    rows = [r for r in tsv("lexicon") if r["confidence"] in ("H", "M")][:240]
    forms = defaultdict(list)
    for r in tsv("occurrences"):
        forms[r["norm"]].append(r)
    grp = {w: (g, j) for g, pair in enumerate(FAMILIES) for j, w in enumerate(pair)}
    for i, r in enumerate(rows):
        if r["norm"] not in grp:
            continue
        with Image.open(ROOT / f"edition/outlines/sheet_{i // 30 + 1:02}.jpg") as f:
            sheet = np.asarray(f.convert("L"))
        ex = sorted(forms[r["norm"]], key=lambda o: (o["alignment"] != "hand", -float(o["logp"])))[
            :8
        ]
        assert " ".join(o["crop"] for o in ex[:5]) == r["exemplars"]
        for j, o in enumerate(ex):
            p = int(o["page"])
            if p in SKIP or o["alignment"] != "hand" or o["norm"] != o["written"]:
                continue
            y, x = (i % 30) * 100 + 2, 190 + j * 150 + 4
            cell = sheet[y : y + 96, x : x + 142]
            yield (
                *grp[o["norm"]],
                p,
                descriptor(cell),
                features(cell)[0],
                descriptor(cell[:, ::-1]),
            )


def transfer(groups, ys, pages, X):
    # Train: average the observed change (long form minus short form)
    # across other families. Compare the projected scores of EVERY positive
    # and negative example within the omitted family. No query-family
    # labels enter the readout. AUC avoids estimating a per-word intercept.
    n = len(FAMILIES)
    # Additionally exclude every page supplying a query of either form in this fold.
    bank = []
    used = []
    for i in range(n):
        valid = ~np.isin(pages, pages[groups == i])
        data = []
        for j in range(n):
            pos = (groups == j) & (ys == 1) & valid
            neg = (groups == j) & (ys == 0) & valid
            data.append(
                X[pos].mean(axis=0) - X[neg].mean(axis=0)
                if pos.any() and neg.any()
                else np.zeros(X.shape[1])
            )
        bank.append(np.array(data))
        used.append(sum(int(np.any(a)) for a in data))
    assert min(used) > 0

    def evaluate(sign):
        auc = []
        for g in range(n):
            other = (sign[:, None] * bank[g]).sum(axis=0)
            score = (X @ other) * sign[g]
            diff = (
                score[(groups == g) & (ys == 1), None] - score[(groups == g) & (ys == 0)][None, :]
            )
            auc.append(float(np.mean((diff > 0) + 0.5 * (diff == 0))))
        return auc

    obs = evaluate(np.ones(n))
    null = np.array([np.mean(evaluate(np.array(s))) for s in product([-1, 1], repeat=n)])
    return {
        "by_pair": {
            a: {
                "support_families": used[i],
                "auc": round(obs[i], 4),
                "short": int(sum((groups == i) & (ys == 0))),
                "long": int(sum((groups == i) & (ys == 1))),
            }
            for i, (a, b) in enumerate(FAMILIES)
        },
        "macro_auc": round(float(np.mean(obs)), 4),
        "swap_tail": rate((null >= np.mean(obs) - 1e-10).sum(), len(null)),
    }


if __name__ == "__main__":
    data = list(samples())
    g, y, pg, tail, whole, left = map(np.stack, zip(*data))
    print(
        json.dumps(
            {
                "tail": transfer(g, y, pg, tail),
                "whole": transfer(g, y, pg, whole),
                "left": transfer(g, y, pg, left),
            },
            indent=2,
            ensure_ascii=False,
        )
    )
