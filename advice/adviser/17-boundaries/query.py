"""Look up a disputed index occurrence in the local, non-test, editorial pool."""

import argparse
from pathlib import Path

import numpy as np


def parse(s):
    v = tuple(map(int, s.split(".")))
    if len(v) != 3:
        raise ValueError("expected page.row.word")
    return v


def lookup(search, variants, cases, n):
    with np.load(search) as src:
        keys = src["keys"]
        words = src["names"]
        original = src["x"]
    with np.load(variants) as src:
        if not np.array_equal(keys, src["keys"]):
            raise ValueError("key mismatch")
        full, removed = src["fs"][2:]
        fallback = src["missing"][2]
    by_key = {tuple(k): i for i, k in enumerate(keys)}
    for k in cases:
        if k not in by_key:
            raise ValueError(
                f"{k} absent, try a labelled non-test word on a manually aligned row"
            )
        i = by_key[k]
        print(".".join(map(str, k)), words[i], "fallback" if fallback[i] else "")
        for name, x in [
            ("original", original),
            ("remove", removed),
            ("complete", full),
        ]:
            s = x @ x[i] / 2
            s[keys[:, 0] == k[0]] = -np.inf
            print(name)
            for j in np.argsort(-s, kind="stable")[:n]:
                if np.isfinite(s[j]):
                    print("  ", ".".join(map(str, keys[j])), words[j], f"{s[j]:.4f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("search", type=Path)
    ap.add_argument("variants", type=Path)
    ap.add_argument("cases", nargs="+", type=parse)
    ap.add_argument("--top", type=int, default=5)
    args = ap.parse_args()
    if args.top < 1:
        ap.error("top must be positive")
    lookup(args.search, args.variants, args.cases, args.top)
