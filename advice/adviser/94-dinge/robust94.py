"""Secondary checks fixed in follow.md after seeing the page 108 pattern."""

import argparse
import csv
import json
from itertools import combinations, product
from pathlib import Path
from unittest.mock import patch

import numpy as np

import collect94 as c
import score94 as scoring

DEPTHS = (0.40, 0.50, 0.60)
LOWS = (0.40, 0.55, 0.70)
LOCAL = c.TARGETS | {
    "108.12.04",
    "108.12.06",
    "108.12.09",
    "108.14.01",
    "108.14.03",
    "108.13.14",
    "108.14.13",
    "123.04.02",
}


def remaining(tile, depth):
    """Horizontal run after last median at or above the chosen level."""
    h, w = tile.shape
    for x in range(w - 1, -1, -1):
        if np.median(np.flatnonzero(tile[:, x])) <= depth * (h - 1):
            return (w - 1 - x) / h
    # No column had ink centred that high.
    return None


def controls(folder):
    bases, m = json.loads((folder / "index.json").read_text())
    out = {}
    with np.load(folder / "tiles.npz", allow_pickle=False) as f:
        for base in bases:
            if not base.endswith("ge"):
                continue
            ids = {
                w: [k for k, v in m.items() if v["word"] == w and v["status"] == "ok"]
                for w in [base, base + "n"]
            }
            val = {
                k: [remaining(f[k], d) for d in DEPTHS]
                for keys in ids.values()
                for k in keys
            }
            comp = [
                (a, b)
                for a, b in product(*ids.values())
                if m[a]["photo"] != m[b]["photo"]
            ]
            out[base] = []
            for i in range(len(DEPTHS)):
                wins = [
                    scoring.credit(val[b][i] - val[a][i])
                    for a, b in comp
                    if val[b][i] is not None and val[a][i] is not None
                ]
                out[base].append([sum(wins), len(wins), len(comp)])
    return out


def local_words():
    windows = {108: [], 123: []}
    with (c.ROOT / "transcription/occurrences.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            p, j, k = (int(r[t]) for t in ("page", "line", "word"))
            key = f"{p:03}.{j:02}.{k:02}"
            if key in LOCAL:
                windows[p].append(
                    (key, r["norm"], tuple(map(int, r["bbox"].split(","))))
                )
    return windows


def check(low):
    pages = c.s.edge.inventory()
    meta, tiles = {}, {}
    for p, rows in local_words().items():

        def variant(rgb):
            return c.s.edge.ink_mask(c.s.edge.darkness(rgb), lo_frac=low)

        with patch.object(c.s, "mask", variant):
            for key, word, box, status, tile in c.s.words((pages[p], rows)):
                if status != "ok":
                    raise ValueError((key, low, status))
                meta[key] = dict(
                    word=word,
                    box=box,
                    remaining=[
                        None if (v := remaining(tile, d)) is None else round(v, 5)
                        for d in DEPTHS
                    ],
                )
                tiles[key] = tile
    if set(meta) != LOCAL:
        raise ValueError("incomplete panel")
    feat = {k: scoring.features(tiles[k]) for k in c.TARGETS}
    same, cross = [], []
    letters = {"108.13.08": "A", "108.14.07": "A", "108.13.13": "B", "108.14.12": "B"}
    for a, b in combinations(sorted(letters), 2):
        group = same if letters[a] == letters[b] else cross
        group.append(scoring.distance(feat[a], feat[b]))
    separation = {
        k: [round(max(v[k] for v in same), 6), round(min(v[k] for v in cross), 6)]
        for k in scoring.VIEWS
    }
    gaps = []
    for earlier, later in [("108.13.13", "108.13.14"), ("108.14.12", "108.14.13")]:
        x, _, w, _ = meta[earlier]["box"]
        gaps.append(meta[later]["box"][0] - x - w)
    return dict(separation=separation, gaps=gaps, local=meta)


def report(folder):
    return dict(
        depths=DEPTHS,
        controls=controls(folder),
        by_low={str(low): check(low) for low in LOWS},
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    print(json.dumps(report(ap.parse_args().folder), sort_keys=True, indent=2))
