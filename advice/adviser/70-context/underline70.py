"""Exploratory feature masks for very wide boxes. No labels used by extent()."""

import json

import numpy as np

from parallel70 import LEFT, RIGHT, box, compare, sample


def extent(ink, ignore):
    h, w = ink.shape
    if w <= 3 * h:
        return ink
    right = ink[:, w // 3 :]
    if right.any(axis=0).mean() < 0.90:
        return ink
    center = np.median(right.nonzero()[0])
    band = np.abs(np.arange(h) - center) <= 0.10 * h
    if right[band].sum() < 0.85 * right.sum():
        return ink
    informative = ink & ~band[:, None]
    x = informative.nonzero()[1]
    if not len(x):
        return ink
    return box((informative if ignore else ink)[:, x.min() : x.max() + 1])


def study(data):
    out = {}
    for ignore in [False, True]:
        kept = {
            p: {k: (w, extent(ink, ignore)) for k, (w, ink) in page.items()}
            for p, page in data.items()
        }
        changed = {
            f"{k[0]}.{k[1]}.{k[2]}": list(v.shape)
            for p, d in kept.items()
            for k, (_, v) in d.items()
            if v is not data[p][k][1]
        }
        out["ignore_band" if ignore else "keep_band"] = {
            "changed": changed,
            **{f"from_{q[0]}": compare(kept, False, q) for q in (LEFT, RIGHT)},
        }
    return out


if __name__ == "__main__":
    print(json.dumps(study(sample()), sort_keys=True, indent=2))
