"""Audit segmentation losses on the 119 permitted pages. No reading files."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import warnings

import cv2
import numpy as np

KITS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KITS / "14-reread"))
from geometry import ROOT, from_original, segment_page
from segment import ridge_lines

EXCLUDED = {25, 45, 64, 85, 91, 113}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def manifest():
    reserved = set(json.loads((ROOT / "config/folds.json").read_bytes())["test_pages_excluded"])
    require(reserved == EXCLUDED, "changed reserved set")
    items = json.loads((ROOT / "annotations/pages_manifest.json").read_bytes())
    allowed = [r for r in items if r["page"] not in EXCLUDED]
    require(len(allowed) == 119 and len({r["page"] for r in allowed}) == 119, "changed manifest")
    return allowed


def reason(seg, keep, owners):
    """Independently recompute the ridge votes. Verify the partition after the size filter."""
    ridge, n, _ = ridge_lines(seg["mask"], seg["scale"])
    y, x = np.nonzero(ridge)
    ids = ridge[y, x]
    width = ridge.shape[1]
    matrix = np.zeros((n+1, width), dtype=np.float32)
    count = np.zeros_like(matrix)
    np.add.at(matrix, (ids, x), y)
    np.add.at(count, (ids, x), 1)
    heights = np.divide(matrix, count, where=count > 0, out=np.full_like(matrix, np.nan))
    labels, groups = {}, defaultdict(list)
    for k in keep:
        x0, y0, w, h, area = map(int, seg["stats"][k])
        for mult in (.5, 4):
            margin = int(mult * seg["scale"])
            span = heights[1:, max(0, x0-margin):x0+w+margin]
            if np.isfinite(span).any():
                break
        else:
            labels[k] = "no_ridge"
            continue
        rows, _ = np.nonzero(seg["lab"][y0:y0+h, x0:x0+w] == k)
        require(len(rows) == area, "incomplete component")
        means = np.nanmean(span, axis=1)
        distances = np.abs(means - (y0 + rows.mean()))
        winner = int(np.nanargmin(distances))
        if distances[winner] > 2 * seg["scale"]:
            labels[k] = "too_far"
        else:
            groups[winner].append(k)
    for group in groups.values():
        if sum(int(seg["stats"][j, 4]) for j in group) < 60:
            labels.update(dict.fromkeys(group, "small_group"))
        else:
            require(all(j in owners for j in group) and len({owners[j] for j in group}) == 1,
                    "retained ridge assignment disagrees")
    require(set(labels) == set(keep) - owners.keys(), "rejection audit disagrees")
    return labels


def inside(stat, lines, stats):
    x, y, w, h = map(int, stat[:4])
    enclosing = [i for i, line in enumerate(lines) if line.x0 <= x and line.y0 <= y
                 and x+w <= line.x1 and y+h <= line.y1]
    flanked = False
    if len(enclosing) == 1:
        intervals = [(int(stats[k][0]), int(stats[k][0]+stats[k][2]))
                     for k in lines[enclosing[0]].cc if stats[k][4] >= 30]
        flanked = any(b <= x for a, b in intervals) and any(a >= x+w for a, b in intervals)
    return enclosing, flanked


def audit(item):
    p = item["page"]
    require(type(p) is int and p not in EXCLUDED, "reserved page")
    cv2.setNumThreads(1)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        seg = segment_page(from_original(item))
        lines, stats = seg["lines"], seg["stats"]
        expected = json.loads((ROOT / "annotations/row_boxes.json").read_bytes())["pages"][f"{p:03d}"]["rows"]
        require([[l.x0, l.y0, l.x1, l.y1] for l in lines] == expected, f"changed segmentation on {p}")
        owners = {k: i for i, line in enumerate(lines) for k in line.cc}
        keep = [i for i in range(1, len(stats)) if stats[i][4] >= 5]
        require(sum(len(l.cc) for l in lines) == len(owners) and set(owners) <= set(keep), "bad ownership")
        labels = reason(seg, keep, owners)
    c = Counter(pages=1, rows=len(lines), components=len(keep),
                pixels=sum(int(stats[k][4]) for k in keep), assigned=len(owners))
    cases = []
    for k, label in sorted(labels.items()):
        x, y, w, h, a = map(int, stats[k])
        c.update(lost=1, lost_pixels=a)
        c[label] += 1
        if a < 60:
            continue
        enclosing, flanked = inside(stats[k], lines, stats)
        c.update(large=1, large_pixels=a, inside=int(bool(enclosing)),
                 unique=int(len(enclosing) == 1), flanked=int(flanked))
        c["large_"+label] += 1
        if flanked:
            cases.append(dict(page=p, row=enclosing[0], component=k, box=[x, y, x+w, y+h], area=a, reason=label))
    c.update(affected_rows=len({r["row"] for r in cases}), affected_pages=int(bool(cases)))
    require(c["lost"]+c["assigned"] == c["components"], "population mismatch")
    return p, c, cases


def census(workers):
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(audit, manifest()))
    rest, all_pages, details = Counter(), Counter(), []
    for p, counts, cases in results:
        all_pages.update(counts)
        if p != 124:
            rest.update(counts)
        details.extend(cases)
    return dict(pages=all_pages, except_124=rest, qualified=rest["flanked"] >= 10 and rest["affected_pages"] >= 3,
                cases=details)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--workers", type=int, default=4)
    opt = ap.parse_args()
    print(json.dumps(census(opt.workers), indent=2))
