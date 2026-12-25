"""Generate four alternative features from full connected components, outside the repo."""

import argparse
import csv
import json
import sys
import warnings
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "16-headings"))
from packet import ROOT, from_original, segment_page
from wider import describe, main_parts


def pools(lab, stats, line, left, right):
    """Match the original cut. Count the pixels of each assigned component."""
    view = lab[max(0, line.y0 - 2) : line.y1 + 2, left:right]
    in_line = np.where(np.isin(view, line.cc), view, 0)
    ids, inside = np.unique(in_line[in_line != 0], return_counts=True)
    total = stats[ids, 4]
    chosen = ids[inside * 10 >= 6 * total]
    clipped = (
        (inside * 10 >= 6 * total)
        & (inside * 10 <= 9 * total)
        & (inside * 5 >= inside.sum())
    )
    best = ids[[inside.argmax()]]

    def restore(parts):
        if not len(parts):
            return None
        s = stats[parts]
        x, y = s[:, :2].min(axis=0)
        x1, y1 = (s[:, :2] + s[:, 2:4]).max(axis=0)
        return np.isin(lab[y:y1, x:x1], parts)

    return bool(clipped.any()), [
        main_parts(in_line != 0, 1),
        restore(best),
        restore(chosen),
        np.isin(in_line, chosen) if len(chosen) else None,
    ]


def variants(job):
    cv2.setNumThreads(1)
    rec, pin, items = job
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("once")
        seg = segment_page(from_original(rec))
    rows = seg["lines"]
    if any([l.x0, l.y0, l.x1, l.y1] != b for l, b in zip(rows, pin, strict=True)):
        raise ValueError(f"moved rows on {rec['page']}")
    out = []
    for k, bbox in items:
        left, _, right, _ = map(int, bbox.split(","))
        clip, patches = pools(seg["lab"], seg["stats"], rows[k[1]], left, right)
        f = [describe(x, seg["scale"]) if x is not None else None for x in patches]
        out.append((k, clip, f))
    return rec["page"], out, sorted({str(w.message) for w in caught})


def build(base, dest, jobs):
    arc = np.load(base)
    keys = [tuple(k) for k in arc["keys"].tolist()]
    names = arc["names"].tolist()
    x = arc["x"]
    lookup = dict(zip(keys, names, strict=True))
    reserved = set(
        json.loads((ROOT / "config/folds.json").read_text())["test_pages_excluded"]
    )
    pin = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    manifest = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    per = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            k = tuple(int(r[c]) for c in ("page", "line", "word"))
            if k not in lookup:
                continue
            if k[0] in reserved or r["alignment"] != "hand" or r["norm"] != lookup[k]:
                raise ValueError(k)
            per[k[0]].append((k, r["bbox"]))
    tasks = [
        (r, pin[f"{r['page']:03d}"]["rows"], per[r["page"]])
        for r in manifest
        if r["page"] in per
    ]
    data = {}
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for pg, out, warns in pool.map(variants, tasks):
            if warns:
                print(pg, warns, flush=True)
            data.update({k: (clip, f) for k, clip, f in out})
    fs = np.empty((4, *x.shape), dtype=x.dtype)
    missing = np.zeros((4, len(keys)), dtype=bool)
    clipped = []
    for i, k in enumerate(keys):
        flag, feats = data[k]
        clipped.append(flag)
        for a, v in enumerate(feats):
            bad = v is None or not np.isfinite(v).all()
            missing[a, i] = bad
            fs[a, i] = x[i] if bad else v
    np.savez(dest, keys=keys, fs=fs, missing=missing, clipped=clipped)
    print(len(per), "pages,", len(keys), "cuts,", sum(clipped), "clipped")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("search", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--jobs", type=int, default=1)
    args = ap.parse_args()
    build(args.search, args.out, args.jobs)
