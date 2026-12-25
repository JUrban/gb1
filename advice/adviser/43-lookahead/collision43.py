"""Rebuild the comparisons on 59 and 76 without publishing any image data."""

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

KITS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KITS / "32-avoidance"))
from inventory import from_original, manifest, segment_page
from phrase import component
from search import load

SIGNS = {
    "17.13": (17, 13, 117),
    "59.04a": (59, 4, 34),
    "76.20a": (76, 20, 226),
    "58.19": (58, 19, 182),
    "59.04e": (59, 4, 35),
    "76.20c": (76, 20, 227),
}


def slope(mask, fraction):
    # y is positive down the page. Equal weight for every column.
    y, x = np.nonzero(mask)
    w = mask.shape[1]
    n = round(w * fraction)
    pop = np.bincount(x, minlength=w)[:n]
    if n < 2 or not np.all(pop):
        raise ValueError("need a complete entry")
    centre = np.bincount(x, weights=y, minlength=w)[:n] / pop
    d = np.arange(n) - (n - 1) / 2
    return round(float((centre @ d) / (d @ d)), 4)


def slopes(keys, idx):
    photos = {p["page"]: p for p in manifest()}
    cv2.setNumThreads(1)
    out = {}
    for name in ["17.13", "59.04a", "76.20a"]:
        p, r, c = SIGNS[name]
        seg = segment_page(from_original(photos[p]))
        x, y, w, h, n = map(int, seg["stats"][c])
        if (
            c not in seg["lines"][r].cc
            or [x, y, x + w, y + h] != keys[idx[name], 4:].tolist()
        ):
            raise ValueError("moved sign")
        mask = seg["lab"][y : y + h, x : x + w] == c
        if mask.sum() != n:
            raise ValueError("incomplete mask")
        out[name] = {str(i): slope(mask, i / 100) for i in [15, 20, 25]}
    return out


def ranks(k, x, source, target):
    if k[source, 0] == k[target, 0]:
        raise ValueError("use other pages")
    scores = x @ x[source]
    pool = (k[:, 0] != k[source, 0]) & (k[:, 2] == 1)
    row = pool & (k[:, 0] == k[target, 0]) & (k[:, 1] == k[target, 1])

    def locate(which):
        idx = np.flatnonzero(which)
        order = idx[np.argsort(-scores[idx], kind="stable")]
        return [int(np.flatnonzero(order == target).item() + 1), len(order)]

    return {
        "cosine": round(float(scores[target]), 6),
        "row": locate(row),
        "other_pages": locate(pool),
    }


def counterexamples():
    # A,B are predicates at 0 and 1. A at the free variable is evaluated at 0.
    out = {}
    for tag in ["implies", "or"]:

        def op(a, b, tag=tag):
            return (not a or b) if tag == "implies" else (a or b)

        for quant, fn in [("all", all), ("exists", any)]:
            failures = []
            for a in range(4):
                for b in range(4):
                    left = fn(op(bool(a & i), bool(b & i)) for i in (1, 2))
                    right = op(bool(a & 1), fn(bool(b & i) for i in (1, 2)))
                    if left != right:
                        failures.append([a, b, left, right])
            out[tag + "_" + quant] = failures
    return out


def run(path):
    k, x = load(path)
    idx = {name: component(k, s) for name, s in SIGNS.items()}
    checks = {}
    for names in (("17.13", "59.04a", "76.20a"), ("58.19", "59.04e", "76.20c")):
        for a in names:
            for b in names:
                if a != b:
                    checks[a + " to " + b] = ranks(k, x, idx[a], idx[b])
    return {
        "addresses": {s: k[i].tolist() for s, i in idx.items()},
        "slopes": slopes(k, idx),
        "matches": checks,
        "failures": counterexamples(),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("census", type=Path)
    print(json.dumps(run(ap.parse_args().census), indent=2))
