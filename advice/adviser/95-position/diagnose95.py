"""Exploratory localization checks after the planned run."""

import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np

import score95 as a

c = a.c
IST = ("089.18.04", "089.18.06", "089.19.02", "089.19.04")


def labels():
    out = {}
    with (c.ROOT / "transcription/occurrences.tsv").open() as f:
        for w in csv.DictReader(f, delimiter="\t"):
            p, j, k = (int(w[x]) for x in ("page", "line", "word"))
            if p in c.EXCLUDE and p != 108:
                continue
            key = f"{p:03}.{j:02}.{k:02}"
            out[key] = w
    return out


def clean(w):
    return w["written"] == w["norm"] and float(w["logp"]) >= -1


def candidates(lab, stats, index):
    x, y, w, h, area = stats.T
    a1, b1, a2, b2 = map(int, index["bbox"].split(","))
    keep = (
        (2 * x + w >= 2 * a1)
        & (2 * x + w < 2 * a2)
        & (2 * y + h >= 2 * b1)
        & (2 * y + h < 2 * b2)
        & (w >= 6)
        & (h >= 6)
        & (area >= 60)
    )
    out = []
    for i in np.flatnonzero(keep):
        if i == 0:
            continue
        xl, yt, ww, hh, pixels = map(int, stats[i])
        tile = (lab[yt : yt + hh, xl : xl + ww] == i).astype(np.uint8)
        out.append(([xl, yt, ww, hh, pixels], tile))
    return sorted(out, key=lambda pair: -pair[0][-1])


def check_ink(rows):
    out = {}
    for page, ids in [(89, IST), (108, a.TARGET)]:
        source = c.s.from_original(c.s.edge.inventory()[page])
        darkness = c.s.edge.darkness(source)
        data = {}
        for low in a.r.LOWS:
            mask = c.s.edge.ink_mask(darkness, lo_frac=low)
            _, lab, stats, _ = cv2.connectedComponentsWithStats(mask)
            groups = [candidates(lab, stats, rows[k]) for k in ids]
            selected = [g[0][1] for g in groups]
            measures = {
                "candidates": {
                    k: [v for v, _ in g] for k, g in zip(ids, groups, strict=True)
                },
                "largest": a.contrast(selected),
            }
            if page == 89:
                upper = min(groups[0], key=lambda entry: entry[0][1])[1]
                measures["upper_first_only"] = a.contrast([upper, *selected[1:]])
            data[str(low)] = measures
        out[str(page)] = data
    return out


def filter_report(folder, rows):
    with np.load(folder / "tiles.npz", allow_pickle=False) as f:
        tiles = {k: f[k] for k in f.files}
    runs = {k: y for k, t in tiles.items() if (y := a.r.remaining(t, 0.5)) is not None}
    threshold, _ = a.target()
    out = {}
    for mode, panels in c.panels().items():
        stats = {}
        for kind, seq in panels.items():
            keep = [pair for pair in seq if all(clean(rows[w.key]) for w in pair)]
            if kind == "parallel":
                stats[kind] = a.parallel(keep, tiles, runs, threshold)
                continue
            stats[kind] = a.paired(keep, runs, threshold)
            for prefix, pairs in (("all", seq), ("clean", keep)):
                stats[kind][prefix + "_both_zero"] = sum(
                    runs.get(x.key) == 0 and runs.get(y.key) == 0 for x, y in pairs
                )
        out[mode] = stats
    return out


def report(folder):
    rows = labels()
    return dict(
        labels={
            k: [rows[k]["written"], float(rows[k]["logp"]), clean(rows[k])]
            for k in IST + a.TARGET
        },
        ink=check_ink(rows),
        filtered=filter_report(folder, rows),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    print(json.dumps(report(ap.parse_args().folder), sort_keys=True, indent=2))
