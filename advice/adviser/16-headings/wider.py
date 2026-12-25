"""Look for similar handwriting across all other non-test pages. Use local files only."""

import argparse
import csv
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from packet import HERE, ROOT, prepare

sys.path.insert(0, str(HERE.parent / "02-comparator"))
from sheets import features


def main_parts(mask, level):
    _n, lab, s, _ = cv2.connectedComponentsWithStats(
        mask.astype("uint8"), connectivity=8
    )
    area = s[1:, 4]
    keep = area >= area.max() * level
    mask = np.r_[False, keep][lab]
    y, x = np.nonzero(mask)
    return mask[y.min() : 1 + y.max(), x.min() : 1 + x.max()]


def describe(mask, scale):
    # Remove tiny marks at both edges. Keep multi-part words such as Vorteil.
    mask = main_parts(mask, 0.12)
    if min(mask.shape) < 3 or mask.sum() < 15:
        return
    h, w = mask.shape
    # Compare both normalised shape and size at the same local writing scale.
    r = min(28 / scale, 84 / h)
    cv = cv2.resize(
        mask.astype("float32"),
        (max(2, round(w * r)), max(2, round(h * r))),
        interpolation=cv2.INTER_AREA,
    )
    h, w = cv.shape
    canvas = np.zeros((96, w + 12), dtype="float32")
    canvas[48 - h // 2 : 48 - h // 2 + h, 6 : 6 + w] = cv
    if canvas.max() < 0.25:
        return
    unit, size, _, _ = features((1 - canvas) * 255)
    return np.concatenate([unit, size]).astype("float32")


def build_page(job):
    got = []
    for key, mask, scale in prepare(job, allow_empty=True):
        f = describe(mask, scale)
        if f is not None and np.isfinite(f).all():
            got.append((key, f))
    return got


def build(dest, jobs):
    folds = json.loads((ROOT / "config/folds.json").read_text())
    reserved = set(folds["test_pages_excluded"])
    pin = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    names = {}
    per = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            key = tuple(int(row[x]) for x in ("page", "line", "word"))
            if key[0] in reserved or row["alignment"] != "hand" or not row["norm"]:
                continue
            if key in names:
                raise ValueError(key)
            names[key] = row["norm"]
            per[key[0]].append((key, row["bbox"]))
    tasks = [
        (r, pin[f"{r['page']:03d}"]["rows"], per[r["page"]])
        for r in manifest
        if r["page"] in per
    ]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        feats = {k: v for batch in pool.map(build_page, tasks) for k, v in batch}
    if set(per) != {t[0]["page"] for t in tasks}:
        raise ValueError("missing pages")
    keys = sorted(feats)
    np.savez(
        dest,
        keys=keys,
        names=[names[k] for k in keys],
        x=np.stack([feats[k] for k in keys]),
        total=len(names),
    )
    print(len(per), "pages,", len(keys), "of", len(names), "cuts usable")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--jobs", type=int, default=1)
    args = ap.parse_args()
    build(args.out, args.jobs)
