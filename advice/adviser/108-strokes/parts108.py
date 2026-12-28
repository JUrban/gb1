"""How much of the effect comes from the lower half, matching nominal gradient mass?"""

import json
from statistics import median

import cv2
import numpy as np

import probe108 as p

f = p.f


def coverage():
    counts = np.zeros(p.reg.SHAPE, dtype=int)
    for dx, dy in f.v.OFFSETS:
        counts[21 + dy : 141 + dy, 121 + dx : 181 + dx] += 1
    return counts


def split(hist, mask):
    """Nearest half of weighted mass, with pixels in row-major order."""
    mass = (hist.sum(-1) * coverage())[mask]
    total = mass.sum()
    if total <= 0:
        raise ValueError("no energy within the nominal detector")
    running = np.r_[0, mass.cumsum()]
    k = int(np.argmin(np.abs(running - total / 2)))
    upper = np.zeros_like(mask)
    upper[mask] = np.arange(len(mass)) < k
    return upper, mask & ~upper, float(running[k] / total)


def contributions(raw, upper, lower, both):
    top = ((raw - upper) + (lower - both)) / 2
    bottom = ((raw - lower) + (upper - both)) / 2
    return top, bottom


def evaluate(train, base, patches, regions, scores):
    parts = []
    views = []
    for i, (label, shapes) in sorted(regions.items()):
        if label != ")" and not label.endswith("y"):
            continue
        gray = patches[i]
        hist = p.gradients(gray)
        mask = p.reg.masks(gray, shapes)[-1]
        upper, lower, fraction = split(hist, mask)
        for mode in p.MODES:
            parts.append((i, mode, label, fraction))
            for patch in (upper, lower):
                views.append(p.grid(p.intervene(hist, patch, mode)))
    ref = f.views(base)["right_avg"][:, f.CENTRE]
    query = f.views(np.stack(views))["right_avg"][:, f.CENTRE]
    scores2 = f.project(
        ref, query, np.array([u.right for u in train], bool), True
    ).reshape(-1, 2)
    groups = {}
    for (i, mode, label, fraction), (top, bottom) in zip(parts, scores2, strict=True):
        group = "arc" if label == ")" else "y"
        arm = mode + ("_first" if group == "arc" else "_next")
        raw = scores[i, "raw"][f.CENTRE]
        both = scores[i, arm][f.CENTRE]
        above, below = contributions(raw, top, bottom, both)
        groups.setdefault(mode + "_" + group, []).append(
            (i, fraction, float(above), float(below))
        )
    result = {}
    for group, rows in groups.items():
        result[group] = dict(
            n=len(rows),
            lower_larger=sum(b > a + p.a.EPS for _, _, a, b in rows),
            lower_positive=sum(b > p.a.EPS for _, _, _, b in rows),
            median_upper=round(median(a for _, _, a, _ in rows), 6),
            median_lower=round(median(b for _, _, _, b in rows), 6),
            sites=[[i, round(w, 6), round(a, 6), round(b, 6)] for i, w, a, b in rows],
        )
    return result


def audit():
    cv2.setNumThreads(1)
    regions = p.reg.load()
    records = p.a.old.c.read()
    train, base = f.develop()
    patches = p.photos(records, regions)
    scores = p.score(train, base, patches, regions)
    if p.summarize(records, regions, scores) != json.loads(
        (p.reg.HERE / "counts.json").read_text()
    ):
        raise ValueError("first experiment did not reproduce")
    return evaluate(train, base, patches, regions, scores)


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
