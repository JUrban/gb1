"""Three-way nearest-sign comparison. Emits measurements only."""

import json
from collections import Counter

import cv2
import numpy as np

from signs86 import POINTS, compare, features, pages, places, samples, threshold

cv2.setNumThreads(1)

LABELS = ("A", "a", "w")
METHODS = ("chamfer", "cosine", "size")
LEVELS = (-0.2, 0.0, 0.2)


def extract(gray, level, union):
    ink = threshold(gray, level)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8))
    area = stats[1:, 4]
    keep = 1 + np.flatnonzero(area * 10 >= area.max()) if union else [1 + area.argmax()]
    mask = np.isin(labels, keep)
    ys, xs = np.nonzero(mask)
    x, y = int(xs.min()), int(ys.min())
    w, h = int(xs.max() + 1 - x), int(ys.max() + 1 - y)
    touched = bool(x == 0 or y == 0 or x + w == gray.shape[1] or y + h == gray.shape[0])
    return mask, (x, y, w, h), touched


def normalize(mask):
    # Same resampling and scores as ink57, retaining any separated strokes.
    x, y, w, h = cv2.boundingRect(mask.astype(np.uint8))
    scale = 48 / max(w, h)
    src = mask[y : y + h, x : x + w].astype(np.float32)
    small = cv2.resize(
        src, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA
    )
    a, b = small.shape
    top, left = (64 - a) // 2, (64 - b) // 2
    canvas = np.zeros((64, 64), np.float32)
    canvas[top : top + a, left : left + b] = small
    fg = canvas >= 0.5
    dist = cv2.distanceTransform(
        (~fg).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE
    )
    blur = cv2.GaussianBlur(canvas, (0, 0), 1.5).ravel()
    return fg, dist, blur / np.linalg.norm(blur)


def closest(ds, refs, method):
    best = {c: min((ds[k][method], k) for k in refs if refs[k] == c) for c in LABELS}
    order = sorted(best, key=best.get)
    pick = order[0] if best[order[0]][0] < best[order[1]][0] else "?"
    return pick, {c: [round(float(v), 4), k] for c, (v, k) in best.items()}


def positions(crops, pad, level):
    ink_points = {}
    info = {}
    for k, _, _, _, (a, b, _, _) in places():
        mask, (x, y, w, h), touch = extract(crops[k], level, True)
        info[k] = [a - pad + x, b - pad + y, w, h, touch]
        if k in POINTS:
            ys, xs = np.nonzero(mask)
            ink_points[k] = np.stack((xs + a - pad, ys + b - pad), axis=1)
    d = {
        k: [
            round(float(np.linalg.norm(ink_points[j] - p, axis=1).min()), 2)
            for j in POINTS
        ]
        for k, p in POINTS.items()
    }
    return {"boxes": info, "distance_to_ink_L_R": d}


def trial(crops, level, union):
    refs = {k: label for k, role, label, *_ in places() if role == "ref"}
    checks = {k: label for k, role, label, *_ in places() if role == "check"}
    shapes = {}
    sizes = {}
    for k, im in crops.items():
        mask, (_, _, w, h), _ = extract(im, level, union)
        shapes[k] = normalize(mask)
        if not union:
            for actual, expected in zip(shapes[k], features(im, level), strict=True):
                np.testing.assert_allclose(actual, expected, rtol=1e-6, atol=1e-7)
        sizes[k] = np.array([w, h])
    scores = {}
    for k in [*checks, *POINTS]:
        scores[k] = {
            j: (
                *compare(shapes[k], shapes[j]),
                float(np.linalg.norm(sizes[k] - sizes[j])),
            )
            for j in refs
        }
    for m, method in enumerate(METHODS):
        preds = {k: closest(ds, refs, m) for k, ds in scores.items()}
        errors = {k: preds[k][0] for k, c in checks.items() if preds[k][0] != c}
        correct = Counter(c for k, c in checks.items() if k not in errors)
        flip = {}
        for k in POINTS:
            flip[k] = [
                j
                for j in refs
                if closest(scores[k], {r: v for r, v in refs.items() if r != j}, m)[0]
                != preds[k][0]
            ]
        yield {
            "method": method,
            "correct": [correct[c] for c in LABELS],
            "errors": errors,
            "picks": [preds[k][0] for k in POINTS],
            "nearest": [preds[k][1] for k in POINTS],
            "changes_on_removal": flip,
        }


def run(images):
    for pad in (0, 2):
        crops = samples(images, pad)
        for level in LEVELS:
            for union in (False, True):
                for r in trial(crops, level, union):
                    yield {"pad": pad, "level": level, "union": union, **r}


def main():
    images = pages()
    for level in LEVELS:
        print(
            json.dumps(
                {"level": level, **positions(samples(images), 0, level)}, sort_keys=True
            )
        )
    for r in run(images):
        print(json.dumps(r, sort_keys=True))


if __name__ == "__main__":
    main()
