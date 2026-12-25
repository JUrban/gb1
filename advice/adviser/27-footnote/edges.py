"""Look for text-bearing pen strokes that never became components in a reader's row."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "14-reread"))
sys.path.insert(0, str(HERE.parent / "21-regions"))
sys.path.insert(0, str(HERE.parents[2] / "src"))
from geometry import ROOT, from_original
from ink import darkness, ink_mask
from locate import longest
from segment import clean_mask, components, text_scale


def review(raw):
    cleaned = clean_mask(raw)
    _, stats, _, ids = components(cleaned)
    scale = float(text_scale(stats, ids))
    lost = ((raw != 0) & (cleaned == 0)).astype("uint8")
    lab, st, _, _ = components(lost)
    wide = []
    flagged = []
    for i, (x, y, w, h, n) in enumerate(st[1:].tolist(), 1):
        if w < 8 * scale or w < 2 * h:
            continue
        wide.append(i)
        if h < scale:
            continue
        track = longest((lab[y : y + h, x : x + w] == i).T, 6 * scale)
        if track:
            flagged.append(
                {"id": i, "box": [x, y, w, h], "span": track[3] - track[1], "ink": n}
            )
    raw_ink = int(np.count_nonzero(raw))
    result = {
        "scale": scale,
        "ink": raw_ink,
        "deleted": int(lost.sum()),
        "components": len(st) - 1,
        "wide": len(wide),
        "flags": flagged,
    }
    return result, lab


def process(job):
    source, folder = job
    cv2.setNumThreads(1)
    if isinstance(source, Path):
        p = 3
        im = Image.open(source).convert("RGB")
    else:
        p = source["page"]
        im = Image.fromarray(from_original(source))
    r, lab = review(ink_mask(darkness(np.asarray(im))))
    if folder:
        for i, flag in enumerate(r["flags"]):
            x, y, w, h = flag["box"]
            a, b, u, v = (
                max(0, x - 60),
                max(0, y - 100),
                min(im.width, x + w + 60),
                min(im.height, y + h + 100),
            )
            crop = np.asarray(im.crop((a, b, u, v)))
            mask = lab[b:v, a:u] == flag["id"]
            layer = np.where(mask[:, :, None], crop, 255)
            view = Image.fromarray(np.vstack([crop, layer]))
            view.thumbnail((1160, 980))
            view.save(folder / f"p{p:03d}_{i}.jpg", quality=95)
    return p, r


def summary(d):
    return {
        k: sum(r[k] for r in d.values())
        for k in ["ink", "deleted", "components", "wide"]
    } | {
        "pages": len(d),
        "removed_pages": sum(bool(r["components"]) for r in d.values()),
        "wide_pages": sum(bool(r["wide"]) for r in d.values()),
        "flagged_pages": sum(bool(r["flags"]) for r in d.values()),
        "flags": sum(len(r["flags"]) for r in d.values()),
    }


def batch(dev, folder, jobs):
    if folder:
        folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    if dev:
        records = [dev]
    else:
        reserved = set(
            json.loads((ROOT / "config/folds.json").read_text())["test_pages_excluded"]
        )
        records = [
            r
            for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text())
            if r["page"] not in reserved
        ]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        d = dict(pool.map(process, [(r, folder) for r in records]))
    if len(d) != len(records):
        raise ValueError("duplicate IDs")
    return {
        "counts": summary(d),
        "candidates": {p: r for p, r in d.items() if r["flags"]},
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--private", type=Path)
    ap.add_argument("--dev", type=Path, help="instead run on rectified 1927 page 3")
    ap.add_argument("--jobs", type=int, default=3)
    args = ap.parse_args()
    print(json.dumps(batch(args.dev, args.private, args.jobs), indent=2))
