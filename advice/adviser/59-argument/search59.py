"""One-example word search on 1927 images 1091 and 1094. Reads no text."""

import json
from functools import lru_cache
from itertools import product
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps

from queries59 import BOX, GROUPS, PAPER

ROOT = Path(__file__).resolve().parents[3]
PHOTO = {2: 1091, 3: 1091, 8: 1094, 9: 1094}


@lru_cache(None)
def density(photo):
    if photo not in PHOTO.values():
        raise ValueError(photo)
    with Image.open(ROOT / f"photos/PB-Vorl1927/IMG_{photo}.jpeg") as im:
        arr = np.asarray(ImageOps.exif_transpose(im).convert("L"), dtype=np.float32)
    assert arr.shape == (3024, 4032)
    local = cv2.GaussianBlur(arr, (0, 0), 12) - arr
    x = np.clip((local - 30.0) / 75.0, 0, 1)
    half = cv2.resize(x, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(half, (0, 0), 1.5)


def region(page, rect):
    x, y, u, v = rect
    return density(PHOTO[page])[y // 2 : (v + 1) // 2, x // 2 : (u + 1) // 2]


def centre(tag, boxes=BOX):
    p, (x, y, u, v) = boxes[tag]
    return p, (x + u) / 2, (y + v) / 2


def surface(ink, template, scales):
    """Score by centre. The image has only the chosen paper rectangle."""
    result = np.zeros_like(ink)
    for a, b in product(scales, repeat=2):
        sample = cv2.resize(template, None, fx=a, fy=b, interpolation=cv2.INTER_LINEAR)
        h, w = sample.shape
        if h > ink.shape[0] or w > ink.shape[1]:
            continue
        scores = cv2.matchTemplate(ink, sample, cv2.TM_CCORR_NORMED)
        # Avoid spuriously large values where the patch is almost entirely blank.
        power = cv2.boxFilter(ink**2, -1, (w, h), normalize=False)
        y, x = h // 2, w // 2
        sl = np.s_[y : y + scores.shape[0], x : x + scores.shape[1]]
        scores[power[sl] < 1e-4] = 0
        np.maximum(result[sl], scores, out=result[sl])
    return result


def peaks(scores, origin, omit, n=100):
    """Peel maxima in order, discarding the query and duplicate placements."""
    x0, y0 = origin
    buf = scores.copy()

    def erase(x, y, r):
        buf[max(y - r, 0) : y + r + 1, max(x - r, 0) : x + r + 1] = 0

    if omit:
        x, y = omit
        cols = np.abs(x0 + 2 * np.arange(buf.shape[1]) - x) <= 50
        rows = np.abs(y0 + 2 * np.arange(buf.shape[0]) - y) <= 50
        buf[np.ix_(rows, cols)] = 0
    for _ in range(n):
        _, score, _, (x, y) = cv2.minMaxLoc(buf)
        if score <= 0:
            return
        yield score, x0 + 2 * x, y0 + 2 * y
        erase(x, y, 12)


def search(query, flip=False, fixed=False, boxes=BOX):
    # The other BOX entries are used only after this function returns.
    p, x, y = centre(query, boxes)
    template = region(*boxes[query])
    if flip:
        template = np.fliplr(template).copy()
    scales = (1,) if fixed else (0.8, 1, 1.2)
    results = []
    for q, rect in PAPER.items():
        mat = surface(region(q, rect), template, scales)
        origin = tuple(i // 2 * 2 for i in rect[:2])
        for s, u, v in peaks(mat, origin, (x, y) if p == q else None):
            results.append((s, q, u, v))
    return sorted(results, reverse=True)[:100]


def locate(hits, target, boxes=BOX):
    p, x, y = centre(target, boxes)
    for rank, (_, q, u, v) in enumerate(hits, 1):
        if p == q and abs(x - u) <= 22 and abs(y - v) <= 22:
            return rank
    return 101


def report():
    cv2.setNumThreads(1)
    out = {}
    for query in ("anchor9", "anchor2", "anchor3", "two"):
        (group,) = [g for g in GROUPS if query in g]
        out[query] = {}
        for kind in ("native", "mirror", "fixed"):
            hits = search(query, kind == "mirror", kind == "fixed")
            ranks = {t: locate(hits, t) for t in group if t != query}
            out[query][kind] = {
                "ranks": ranks,
                "top10_known": sum(r <= 10 for r in ranks.values()),
                "first3": [(p, x, y) for _, p, x, y in hits[:3]],
            }
    return out


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
