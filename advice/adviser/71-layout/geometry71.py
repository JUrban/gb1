"""Test a two-strip merge using only ink geometry and the two word counts."""

import argparse
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "14-reread"), str(ROOT / "src")]
from geometry import from_original
from segment import segment_page


def folds():
    cfg = json.loads((ROOT / "config/folds.json").read_text())
    out = {p: f["fold"] for f in cfg["folds"] for p in f["pages"]}
    assert set(cfg["test_pages_excluded"]) == {25, 45, 64, 85, 91, 113}
    assert not out.keys() & set(cfg["test_pages_excluded"])
    return out


def overlap(a, b):
    _, y, _, v = a
    _, z, _, w = b
    return 2 * (min(v, w) - max(y, z)) >= min(v - y, w - z)


def pairs(boxes):
    return [i for i in range(len(boxes) - 1) if overlap(boxes[i], boxes[i + 1])]


def jobs():
    manifest = {
        r["page"]: r
        for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    }
    boxes = json.loads((ROOT / "annotations/row_boxes.json").read_text())["pages"]
    for p in sorted(folds()):
        yield manifest[p], boxes[f"{p:03}"]["rows"]


def extract(job):
    rec, pin = job
    p = rec["page"]
    use = pairs(pin)
    result = {f"{p}.pairs": np.array(use, dtype=int)}
    if not use:
        return result
    cv2.setNumThreads(1)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("once", RuntimeWarning)
        seg = segment_page(from_original(rec))
    for warning in seen:
        if not (
            warning.category == RuntimeWarning
            and "invalid value encountered in scalar divide" in str(warning.message)
        ):
            raise warning.category(warning.message)
    lines = seg["lines"]
    if pin != [[line.x0, line.y0, line.x1, line.y1] for line in lines]:
        raise ValueError(f"row boxes differ on page {p}, check OpenCV and reshoots")
    result[f"{p}.warning"] = int(bool(seen))
    # Scale times two makes all thresholds and masses exact integers.
    scale2 = round(2 * seg["scale"])
    assert scale2 == 2 * seg["scale"] > 0
    result[f"{p}.scale"] = scale2
    for i in sorted({k for j in use for k in (j, j + 1)}):
        line = lines[i]
        ink = np.isin(seg["lab"][line.y0 : line.y1], line.cc)
        w = ink.sum(axis=0)
        # Preserve an integer first moment for the follow-up on local height.
        result[f"{p}.{i}.y"] = np.arange(line.y0, line.y1) @ ink
        result[f"{p}.{i}.w"] = w
        result[f"{p}.{i}"] = np.clip(10 * w - scale2, 0, 2 * scale2)
    return result


def build(path, workers):
    out = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for data in pool.map(extract, jobs()):
            out.update(data)
    with path.open("xb") as f:
        np.savez_compressed(f, **out)


def locations(w, n, scale2, gaps=True):
    """Find n strip positions. All columns in w share page coordinates."""
    x = np.flatnonzero(w)
    if n < 1 or not len(x):
        raise ValueError("need ink and a positive count")
    breaks = []
    if gaps:
        blank = np.diff(x) - 1
        cuts = [i for i in range(len(blank)) if 4 * blank[i] >= scale2]
        breaks = [i + 1 for i in sorted(cuts, key=lambda i: -blank[i])[: n - 1]]
    pieces = np.split(x, sorted(breaks))
    mass = [w[sub].cumsum() for sub in pieces]
    count = [1] * len(pieces)
    for _ in range(n - len(pieces)):
        j = max(range(len(count)), key=lambda i: mass[i][-1] / (count[i] + 0.5))
        count[j] += 1
    positions = []
    for sub, c, k in zip(pieces, mass, count):
        # First column whose cumulative mass reaches each bin's midpoint.
        positions.extend(
            sub[np.searchsorted(2 * k * c, c[-1] * np.arange(1, 2 * k, 2))].tolist()
        )
    return positions


def plain(n, m):
    return [(0, j) for j in range(n)] + [(1, j) for j in range(m)]


def exclusive(a, b):
    smaller = min(np.count_nonzero(a), np.count_nonzero(b))
    return smaller > 0 and 10 * np.count_nonzero((a > 0) & (b > 0)) <= smaller


def predict(profiles, n, m, *, gaps=True, guard=True):
    original = plain(n, m)
    if not n or not m or profiles is None:
        return original
    a, b, scale2 = profiles
    if not a.any() or not b.any() or (guard and not exclusive(a, b)):
        return original
    pos = locations(a, n, scale2, gaps), locations(b, m, scale2, gaps)
    return sorted(original, key=lambda ij: pos[ij[0]][ij[1]])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    ap.add_argument("--jobs", type=int, default=2)
    args = ap.parse_args()
    build(args.output, args.jobs)
