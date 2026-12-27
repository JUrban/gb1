"""Repeat the triplet comparison from points. No manual crop boundaries."""

import json
from collections import Counter
from itertools import product

import cv2
import numpy as np

from score86 import METHODS, closest, normalize
from signs86 import POINTS, compare, pages, places, threshold


def select(page, point):
    x, y = point
    x0, y0 = max(0, x - 70), max(0, y - 70)
    ink = threshold(page[y0 : y + 71, x0 : x + 71], 0)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8))
    keep = np.flatnonzero(stats[:, 4] >= 12)
    v, u = np.nonzero(np.isin(labels, keep[keep > 0]))
    if not len(v):
        raise ValueError("No component at point")
    i = np.argmin((x0 + u - x) ** 2 + (y0 + v - y) ** 2)
    k = labels[v[i], u[i]]
    a, b, w, h = map(int, stats[k, :4])
    return labels[b : b + h, a : a + w] == k, (a + x0, b + y0, w, h)


def cuts(images):
    for k, role, label, p, (a, b, c, d) in places():
        x, y = POINTS.get(k, ((a + c) // 2, (b + d) // 2))
        for dx, dy in [(0, 0)] if role == "ref" else product((-12, 0, 12), repeat=2):
            mask, rect = select(images[p], (x + dx, y + dy))
            yield k, role, label, dx, dy, mask, rect


def evaluate(images):
    refs = {}
    labels = {}
    rows = {}
    for k, role, label, dx, dy, mask, rect in cuts(images):
        feat = normalize(mask)
        rec = rows.setdefault(k, {"role": role, "label": label})
        if dx == dy == 0:
            rec["rect"] = rect
        if role == "ref":
            labels[k] = label
            refs[k] = feat
            continue
        ds = {j: compare(feat, f) for j, f in refs.items()}
        for i, method in enumerate(METHODS[:2]):
            pred, scores = closest(ds, labels, i)
            if dx == dy == 0:
                rec[method] = {"centre": pred, "closest": scores}
            rec.setdefault(method + "_grid", Counter())[pred] += 1
    return rows


if __name__ == "__main__":
    for k, v in evaluate(pages()).items():
        print(json.dumps({"id": k, **v}, sort_keys=True))
