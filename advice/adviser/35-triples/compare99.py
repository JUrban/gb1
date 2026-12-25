"""Compare two competing readings against automatic components and the old gallery."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

KITS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KITS / "32-avoidance"))
from phrase import component
from search import ROOT, load

PROBES = [(99, 7, 51), (99, 17, 177), (99, 21, 225), (99, 12, 127), (99, 18, 188)]
CONTROLS = [
    (100, 11, 151),
    (100, 12, 166),
    (100, 12, 159),
    (100, 15, 190),
    (98, 7, 148),
    (98, 13, 209),
    (99, 3, 10),
    (43, 20, 211),
]


def report(inventory, gallery):
    k, v = load(inventory)
    with np.load(gallery) as a:
        g = a["keys"]
        w = a["names"]
        x = a["x"].astype(float)
    if set(g[:, 0]) & set(
        json.loads((ROOT / "config/folds.json").read_text())["test_pages_excluded"]
    ):
        raise ValueError("reserved gallery")
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    locs = {
        str(p) + "." + str(r) + "." + str(c): component(k, (p, r, c))
        for p, r, c in PROBES + CONTROLS
    }
    out = {}
    for tag, i in list(locs.items())[: len(PROBES)]:
        allowed = np.flatnonzero(
            (g[:, 0] != k[i, 0]) & ~((g[:, :2] == [22, 20]).all(axis=1))
        )
        scores = x @ v[i]
        best = allowed[np.argsort(-scores[allowed], kind="stable")[:8]]
        top = [[g[h].tolist(), str(w[h]), round(float(scores[h]), 6)] for h in best]
        out[tag] = {
            "other_page_labels": top,
            "cosine": {
                name: round(float(v[i] @ v[h]), 6) for name, h in locs.items() if h != i
            },
        }
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("inventory")
    p.add_argument("gallery")
    opt = p.parse_args()
    print(json.dumps(report(opt.inventory, opt.gallery), indent=2, ensure_ascii=False))
