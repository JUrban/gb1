"""From page and row addresses to a set of unlabelled token features per line."""

import argparse
import json
import sys
import warnings
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

KITS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KITS / "16-headings"), str(KITS / "13-choices")]
from compare import folds_data
from packet import ROOT, from_original, segment_page
from wider import describe


def crop(job):
    cv2.setNumThreads(1)
    rec, pin, indices = job
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("once")
        seg = segment_page(from_original(rec))
    if [[r.x0, r.y0, r.x1, r.y1] for r in seg["lines"]] != pin:
        raise ValueError(f"moved rows on {rec['page']}")
    out = []
    attempted = 0
    for i in indices:
        for j, t in enumerate(seg["lines"][i].tokens):
            attempted += 1
            patch = seg["lab"][t.y0 : t.y1, t.x0 : t.x1]
            mask = np.isin(patch, t.cc)
            feat = describe(mask, seg["scale"]) if mask.any() else None
            if feat is not None and np.isfinite(feat).all():
                out.append(((rec["page"], i, j), feat))
    return rec["page"], out, attempted, sorted({str(w.message) for w in caught})


def jobs(keys):
    folds = json.loads((ROOT / "config/folds.json").read_text())
    pages = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    pin = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    per = defaultdict(list)
    for p, i in sorted(keys):
        if p in folds["test_pages_excluded"] or i < 0 or i in per[p]:
            raise ValueError((p, i))
        per[p].append(i)
    tasks = [
        (r, pin[f"{r['page']:03d}"]["rows"], per[r["page"]])
        for r in pages
        if r["page"] in per
    ]
    if sorted(per) != sorted(t[0]["page"] for t in tasks):
        raise ValueError("incomplete manifest")
    return tasks


def build(dest, workers):
    keys = [t["key"] for _, rows in folds_data() for t, _, _ in rows]
    tasks = jobs(keys)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        batches = list(pool.map(crop, tasks))
    results = [row for _, batch, _, _ in batches for row in batch]
    addresses, features = zip(*results, strict=True)
    np.savez(dest, rows=keys, keys=addresses, x=np.stack(features))
    return {
        "pages": len(tasks),
        "rows": len(keys),
        "tokens": sum(n for _, _, n, _ in batches),
        "usable": len(features),
        "warnings": {str(p): w for p, _, _, w in batches if w},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("--jobs", type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(build(args.out, args.jobs), indent=2))
