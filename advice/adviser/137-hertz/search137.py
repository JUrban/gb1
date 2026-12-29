"""Find seven formula images on the entire next leaf using no target boxes."""

from itertools import product

import cv2
import numpy as np
from scipy.signal import fftconvolve

from ink137 import boxes, photos
from proof137 import ORDERS, ROWS, legal, previous, reference
from score137 import matches


def half(im):
    h, w = im.shape
    return cv2.resize(
        im.astype(np.float32), (w // 2, h // 2), interpolation=cv2.INTER_AREA
    )


def smooth(im):
    return cv2.GaussianBlur(im, (0, 0), 1.5)


def normalized(target, template, integrals):
    """Pearson correlation. Exclude windows at the numerical variance floor."""
    h, w = template.shape

    def sums(a):
        return a[h:, w:] - a[:-h, w:] - a[h:, :-w] + a[:-h, :-w]

    centered = template.astype(np.float64) - template.mean(dtype=np.float64)
    norm = np.sqrt((centered**2).sum())
    if norm == 0:
        raise ValueError("constant template")
    energy = sums(integrals[1]) - sums(integrals[0]) ** 2 / (h * w)
    dot = fftconvolve(target, centered[::-1, ::-1] / norm, mode="valid")
    usable = energy > 1e-7
    return np.divide(
        dot,
        np.sqrt(np.maximum(energy, 0)),
        out=np.full_like(dot, -np.inf),
        where=usable,
    )


def scale(source, fx, fy):
    return smooth(
        cv2.resize(source, None, fx=fx / 10, fy=fy / 10, interpolation=cv2.INTER_LINEAR)
    )


def scan(source, target, integrals):
    """Keep the best horizontal position, width and score by vertical centre."""
    best = np.full(len(target), -np.inf)
    loc = np.zeros((len(target), 3), dtype=int)
    for fx, fy in product(range(9, 15), range(9, 13)):
        template = scale(source, fx, fy)
        h, w = template.shape
        scores = normalized(target, template, integrals)
        left = scores.argmax(axis=1)
        i = np.arange(len(left))
        y = i + h // 2
        v = scores[i, left]
        improve = v > best[y]
        best[y[improve]] = v[improve]
        loc[y[improve], 0] = left[improve]
        loc[y[improve], 1] = left[improve] + w
        loc[y[improve], 2] = h
    return best, loc


def evidence(images):
    src = half(images[43])
    target = smooth(half(images[44])).astype(np.float64)
    integrals = cv2.integral2(target, sdepth=cv2.CV_64F, sqdepth=cv2.CV_64F)
    curves, locations = [], []
    for x0, _, _, x3, y0, y1 in boxes(source_only=True).values():
        curve, loc = scan(src[y0:y1, x0:x3], target, integrals)
        curves.append(curve)
        locations.append(loc)
    return np.array(curves), np.array(locations)


def verify(images, scores, loc, pred):
    """Check all selected windows by a separate, direct Pearson calculation."""
    src = half(images[43])
    page = smooth(half(images[44])).astype(np.float64)
    for j, (x0, _, _, x3, y0, y1) in enumerate(boxes(source_only=True).values()):
        tile = src[y0:y1, x0:x3]
        templates = [
            scale(tile, fx, fy) for fx, fy in product(range(9, 15), range(9, 13))
        ]
        for ys in pred.values():
            y = ys[j]
            left, right, h = loc[j, y]
            top = y - h // 2
            patch = page[top : top + h, left:right]
            (t,) = [a for a in templates if a.shape == patch.shape]
            direct = np.corrcoef(t.ravel(), patch.ravel())[0, 1]
            if not np.isfinite(direct) or abs(direct - scores[j, y]) > 1e-7:
                raise ValueError("correlation failed direct check")


def placement(scores, order, gap=30):
    """For each prefix and exact final y, store the best attainable sum."""
    if gap <= 0:
        raise ValueError("positive gap required")
    ends = [scores[order[0]]]
    for j in order[1:]:
        nxt = np.full(scores.shape[1], -np.inf)
        nxt[gap:] = scores[j, gap:] + np.maximum.accumulate(ends[-1][:-gap])
        ends.append(nxt)
    value = ends[-1].max()
    if not np.isfinite(value):
        raise ValueError("no feasible placement")
    locations = np.empty(len(order), dtype=int)
    until = scores.shape[1]
    for j, curve in zip(reversed(order), reversed(ends), strict=True):
        locations[j] = int(curve[:until].argmax())
        until = locations[j] - gap + 1
    return value, locations


def predict(scores):
    rules, start, goal = previous()
    choices = {order: placement(scores, order) for order in ORDERS}
    pred = {"independent": scores.argmax(axis=1)}
    for mode, allowed in (
        ("one each", ORDERS),
        ("simultaneous", legal(rules, start, goal)),
        ("sequential", legal(rules, start, goal, True)),
    ):
        winner = max(allowed, key=lambda k: choices[k][0])
        pred[mode] = choices[winner][1]
    return pred


def evaluate(scores, loc, pred):
    # Only scoring uses the target readings and geometry.
    refs = reference()
    rules, _, _ = previous()
    gold = tuple(rules.index(refs[r]) for r in ROWS)
    target = boxes()
    for mode, ys in pred.items():
        order = tuple(np.argsort(ys, kind="stable"))
        hits = []
        for j, y in enumerate(ys):
            row = ROWS[gold.index(j)]
            x0, x1, _ = loc[j, y]
            a, _, _, b, t, u = target[f"44.{row:02}"]
            dy = y - (t + u) / 2
            iou = max(0, min(x1, b) - max(x0, a)) / (max(x1, b) - min(x0, a))
            hits.append(
                (
                    row,
                    int(y),
                    int(x0),
                    int(x1),
                    round(float(scores[j, y]), 3),
                    float(dy),
                    round(float(iou), 3),
                    bool(abs(dy) <= 20 and iou >= 0.5),
                )
            )
        yield mode, "".join(rules[j][1] for j in order), matches(order, gold), hits


if __name__ == "__main__":
    pages = photos()
    s, x = evidence(pages)
    predictions = predict(s)
    verify(pages, s, x, predictions)
    for mode, heads, n, hits in evaluate(s, x, predictions):
        print(
            mode, heads, "correct order slots", n, "localized", sum(t[-1] for t in hits)
        )
        print("row, y, left, right, score, dy, horizontal IoU, correct")
        for hit in sorted(hits):
            print(*hit)
