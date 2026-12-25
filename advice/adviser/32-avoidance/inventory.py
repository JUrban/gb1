"""Private inventory of automatically segmented tokens and connected components."""

import argparse
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

KITS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KITS / "16-headings"))
from packet import ROOT, from_original, segment_page
from wider import describe


def page(rec):
    cv2.setNumThreads(1)
    p = rec["page"]
    pin = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"][
        f"{p:03d}"
    ]["rows"]
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("once")
        seg = segment_page(from_original(rec))
    if [[r.x0, r.y0, r.x1, r.y1] for r in seg["lines"]] != pin:
        raise ValueError(f"rows moved on {p}")
    items = []

    def add(i, t, j, bounds, cc):
        x, y, u, v = bounds
        view = seg["lab"][y:v, x:u]
        mask = np.isin(view, cc)
        if mask.any():
            q = describe(mask, seg["scale"])
            if q is not None and np.isfinite(q).all():
                items.append(([p, i, t, j, x, y, u, v], q))

    seen = set()
    for i, line in enumerate(seg["lines"]):
        for j, t in enumerate(line.tokens):
            add(i, 0, j, (t.x0, t.y0, t.x1, t.y1), t.cc)
        for c in sorted(line.cc):
            if c in seen:
                raise ValueError("repeated component")
            seen.add(c)
            x, y, w, h, area = seg["stats"][c]
            if min(w, h) < 3 or area < 15:
                continue
            add(i, 1, c, (x, y, x + w, y + h), [c])
    return p, items, sorted({str(w.message) for w in caught})


def manifest():
    reserved = json.loads((ROOT / "config/folds.json").read_text())[
        "test_pages_excluded"
    ]
    tasks = [
        r
        for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text())
        if r["page"] not in reserved
    ]
    if len({t["page"] for t in tasks}) != 119 or len(tasks) != 119:
        raise ValueError("changed page list")
    return tasks


def build(dest, n):
    if dest.resolve().is_relative_to(ROOT):
        raise ValueError("keep the arrays outside this checkout")
    tasks = manifest()
    with ProcessPoolExecutor(max_workers=n) as pool:
        batches = list(pool.map(page, tasks))
    keys, x = zip(*(record for p, items, _ in batches for record in items), strict=True)
    k = np.array(keys)
    np.savez(dest, keys=k, x=np.stack(x))
    return {
        "pages": len(tasks),
        "tokens": int((k[:, 2] == 0).sum()),
        "components": int((k[:, 2] == 1).sum()),
        "warnings": {str(p): w for p, _, w in batches if w},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--jobs", type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(build(args.out, args.jobs), indent=2))
