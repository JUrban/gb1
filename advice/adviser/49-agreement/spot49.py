"""Two-word detector in the original component stream, without query word boxes."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from diagonal49 import PAIR, dataset, offset
from search49 import ROOT, keep, metadata, units


def proposals(census):
    pg = metadata()
    _, x, v = dataset(census, training_only=True)
    if len(x) != 37 or set(x[:, 0]) != {0, 1}:
        raise ValueError("training sample")
    centers = [x[x[:, 1] == j, 2].mean() for j in (0, 1)]
    if not centers[0] > centers[1]:
        raise ValueError("reversed sign positions")
    boxes = defaultdict(dict)
    with np.load(census) as f:
        k = f["keys"].tolist()
        for i, (p, r, t, _, *b) in enumerate(k):
            if t == 1 and pg.get(p, -1) >= 2 and keep((p, r)):
                boxes[p, r][i] = b
        indices = []
        offsets = []
        for by_position in boxes.values():
            for i in by_position:
                pos = offset(by_position, i)
                if pos is not None:
                    indices.append(i)
                    offsets.append(pos)
        sim = units(f["x"][indices].astype(float)) @ v.T
    found = []
    for i, z, s in zip(indices, offsets, sim, strict=True):
        j = int(np.argmax(s))
        if s[j] < 0.98:
            continue
        p, r, _, cc, left, _, right, _ = k[i]
        found.append(
            {
                "key": [p, r],
                "component": cc,
                "x": (left + right) / 2,
                "cosine": round(float(s[j]), 10),
                "local": PAIR[int(z < sum(centers) / 2)],
                "zero": PAIR[int(z < 0)],
                "shape": PAIR[int(x[j, 1])],
            }
        )
    return {
        "components": sum(map(len, boxes.values())),
        "with_context": len(indices),
        "offers": found,
    }


def freeze(census):
    return (
        json.dumps(
            proposals(census), ensure_ascii=False, allow_nan=False, sort_keys=True
        )
        + "\n"
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("census", type=Path)
    ap.add_argument("out", type=Path)
    opt = ap.parse_args()
    if opt.out.resolve().is_relative_to(ROOT):
        raise ValueError("keep proposed locations private")
    s = freeze(opt.census)
    with opt.out.open("x", encoding="utf8") as f:
        f.write(s)
