"""Find the headings and their closest non-test parallels by cosine on the unlabelled inventory."""

import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
# Page, row, horizontal point inside the sign on the rectified originals.
QUERIES = {"A": (32, 28, 370), "B": (33, 14, 195), "C": (58, 18, 144)}


def locate(keys, t, q):
    p, i, x = q
    found = np.flatnonzero(
        (keys[:, 0] == p)
        & (keys[:, 1] == i)
        & (keys[:, 2] == t)
        & (keys[:, 4] <= x)
        & (keys[:, 6] > x)
    )
    if len(found) != 1:
        raise ValueError(f"not one outline for {t} and {q}: {keys[found].tolist()}")
    return found[0]


def rank(keys, vectors, t, queries=QUERIES):
    targets = {k: locate(keys, t, q) for k, q in queries.items()}
    out = {}
    for k, index in targets.items():
        others = np.flatnonzero((keys[:, 0] != keys[index, 0]) & (keys[:, 2] == t))
        if not len(others):
            raise ValueError("empty search")
        scores = vectors @ vectors[index]
        order = others[np.argsort(-scores[others], kind="stable")]
        out[k] = {
            "query": keys[index].tolist(),
            "candidates": len(others),
            "targets": {
                name: {
                    "rank": int(np.flatnonzero(order == j)[0] + 1),
                    "score": round(float(scores[j]), 6),
                }
                for name, j in targets.items()
                if name != k
            },
            "top": [
                keys[j].tolist() + [round(float(scores[j]), 6)] for j in order[:10]
            ],
        }
    return out


def load(path):
    with np.load(path) as a:
        keys = a["keys"]
        vectors = a["x"].astype(float)
    reserved = set(
        json.loads((ROOT / "config/folds.json").read_text())["test_pages_excluded"]
    )
    if (
        reserved & set(keys[:, 0])
        or len(set(keys[:, 0])) != 119
        or not np.isfinite(vectors).all()
        or (np.linalg.norm(vectors, axis=1) == 0).any()
    ):
        raise ValueError("invalid inventory")
    return keys, vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("inventory")
    args = parser.parse_args()
    k, x = load(args.inventory)
    print(
        json.dumps(
            {tag: rank(k, x, t) for t, tag in enumerate(["token", "component"])},
            indent=2,
        )
    )
