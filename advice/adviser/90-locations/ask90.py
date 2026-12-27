"""Pick references and a pair of test rectangles without the query's lower ink."""

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

import collect90 as c

sys.path.insert(0, str(c.PREVIOUS))
import forecast89 as f  # noqa: E402

RECTS = [(x, y) for y in (4, 12, 20) for x in (0, 12, 24, 36)]
FIXED = RECTS.index((12, 4))
FIELDS = "query a b k ref_a width_a dx_a dy_a ref_b width_b dx_b dy_b x y".split()


def load(path):
    with np.load(path, allow_pickle=False) as z:
        meta = json.loads(str(z["metadata"]))
        photos = c.s.edge.inventory()
        tiles = {
            k: (z[k] > 0).astype(np.float32)
            for k, (_, _, s) in meta.items()
            if s == "ok"
        }
        source = {k: photos[int(k[:3])]["photo"] for k in tiles}
        by = defaultdict(list)
        for k in sorted(tiles):
            by[meta[k][0]].append(k)
    return tiles, source, by


def banks(key, a, b, source, by):
    def others(word):
        seen = {source[key]}
        out = []
        for k in by[word]:
            if source[k] not in seen:
                out.append(k)
                seen.add(source[k])
        return out

    left, right = others(a), others(b)
    k = min(len(left), len(right), 3)
    return left[:k], right[:k]


def contrast(ink):
    """Left minus reflected right in each 12 by 8 tile after a guard band."""
    if ink.shape != (32, 96):
        raise ValueError("wrong normalized size")
    delta = (ink - ink[:, ::-1])[4:28, :48].astype(float)
    return delta.reshape(3, 8, 4, 12).mean(axis=(1, 3)).ravel()


def location(first, second):
    return int(np.argmax(np.abs(contrast(first) - contrast(second))))


def ask(top, left, right, refs):
    view, _ = f.query_view(top)
    fits = []
    lower = []
    for choices in (left, right):
        k, reg = f.winner(view, choices, refs)
        fits.extend((k, reg.width, reg.dx, reg.dy))
        _, tail = f.predict(len(view), refs[k], reg)
        lower.append(tail)
    return (*fits, *RECTS[location(*lower)])


def run(path):
    tiles, source, by = load(path)
    refs = {k: f.templates(tile) for k, tile in tiles.items()}
    questions = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    questions.writerow(FIELDS)
    pairs, _ = c.inventory()
    for a, b in pairs:
        for key in by[a] + by[b]:
            left, right = banks(key, a, b, source, by)
            if not left:
                questions.writerow((key, a, b, 0, *(["-"] * 10)))
                continue
            tile = tiles[key]
            # Only pass reference images and the already cut observation.
            info = ask(
                tile[: round(0.75 * len(tile))],
                left,
                right,
                {k: refs[k] for k in left + right},
            )
            questions.writerow((key, a, b, len(left), *info))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("private_npz", type=Path)
    run(ap.parse_args().private_npz)
