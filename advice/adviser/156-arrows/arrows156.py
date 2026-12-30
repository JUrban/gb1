"""One-example arrow detector on whole rectified leaves. Coordinates in camera pixels."""

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import median_filter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "155-local"))
import ink155 as ink

DEV = range(31, 36)
NEXT = (36, 37)
MIN_SCORE = 0.67


def masks(pages):
    allowed = ink.f.pages()
    if not set(pages) <= set(DEV) | set(NEXT):
        raise ValueError("page out of scope")
    cv2.setNumThreads(1)
    records = json.loads((ink.f.ROOT / "annotations/pages_manifest.json").read_text())
    found = {}
    for r in records:
        p = r["page"]
        if p in pages:
            if allowed[p] != r["photo"]:
                raise ValueError("unexpected photo")
            found[p] = ink.ink_mask(ink.darkness(ink.from_original(r)))
    return found


@dataclass(frozen=True)
class Arrow:
    x: int
    y: int
    w: int
    score: float


def profile(tile):
    """A nearly continuous thin shaft broadens toward the tip."""
    h, w = tile.shape
    shaft = tile[:, round(w * 0.17) : round(w * 0.58)]
    tip = tile[:, round(w * 0.6) : round(w * 0.9)]
    spans = np.count_nonzero(shaft, axis=0)
    rows = np.flatnonzero(tip.any(axis=1))
    thickness = np.median(spans)
    return (
        len(rows) > 0
        and np.mean(spans > 0) >= 0.85
        and thickness <= min(12, 0.29 * h)
        and np.mean(spans) <= 12
        and np.ptp(rows) >= max(0.36 * h, 1.6 * thickness)
    )


def search(image, source, mode="scaled", threshold=MIN_SCORE):
    """Correlate against the short arrow on 31.05 including a white margin."""
    if mode not in ("scaled", "fixed", "mirror"):
        raise ValueError(mode)
    patch = source[538:580, 1190:1262]
    if mode == "mirror":
        patch = np.fliplr(patch)
    # Three camera pixels per sample. Account for the actual rounded ratios.
    h, w = image.shape
    a = cv2.resize(
        image.astype(np.float32) / 255, (w // 3, h // 3), interpolation=cv2.INTER_AREA
    )
    sx, sy = w / a.shape[1], h / a.shape[0]
    sizes = (
        [(24, 14)]
        if mode == "fixed"
        else [(x, y) for x in (20, 24, 30, 36, 42, 48) for y in (12, 16, 20, 24)]
    )
    sums, squares = cv2.integral2(a, sdepth=cv2.CV_64F, sqdepth=cv2.CV_64F)
    peaks = []
    for tw, th in sizes:
        t = cv2.resize(
            patch.astype(np.float32) / 255, (tw, th), interpolation=cv2.INTER_AREA
        )
        t -= t.mean()
        t /= np.linalg.norm(t)
        # Compute window variance in double precision, avoiding empty-window peaks.

        def total(z, dy=th, dx=tw):
            return z[dy:, dx:] - z[:-dy, dx:] - z[dy:, :-dx] + z[:-dy, :-dx]

        energy = total(squares) - total(sums) ** 2 / (tw * th)
        s = cv2.matchTemplate(a, t, cv2.TM_CCORR) / np.sqrt(np.maximum(energy, 1))
        yy, xx = np.where(
            (s >= threshold) & (s == cv2.dilate(s, np.ones((5, 5), np.uint8)))
        )
        for i, j in zip(yy, xx, strict=True):
            # Narrow peaks often come from individual letters.
            if tw <= 24 and s[i, j] < 0.75:
                continue
            tile = image[
                round(i * sy) : round((i + th) * sy),
                round(j * sx) : round((j + tw) * sx),
            ]
            if not profile(tile if mode != "mirror" else np.fliplr(tile)):
                continue
            peaks.append(
                Arrow(
                    round((j + tw / 2) * sx),
                    round((i + th / 2) * sy),
                    round(tw * sx * 0.75),
                    float(s[i, j]),
                )
            )
    kept = []
    for peak in sorted(peaks, key=lambda z: -z.score):
        if all(abs(peak.x - b.x) > 50 or abs(peak.y - b.y) > 32 for b in kept):
            kept.append(peak)
    return sorted(kept, key=lambda z: (z.y, z.x))


def point(group):
    return tuple(int((d.min() + d.max()) // 2) for d in group)


def separate(image):
    """Detach letters from long horizontal rules, preserving their bodies."""
    clean = image.copy()
    for g in ink.pieces(image):
        w = ink.span(g)
        if w < 200 or np.ptp(g[1]) > w * 0.25:
            continue
        x, y = g
        start = x.min()
        mid = np.bincount(x - start, weights=y) / np.bincount(x - start)
        line = median_filter(mid, size=65, mode="nearest")
        if np.mean(abs(mid - line) < 6) < 0.75:
            continue
        sel = abs(y - line[x - start]) <= 7
        clean[y[sel], x[sel]] = 0
    return ink.pieces(clean)


def associate(image, arrows, detach=True):
    """Look for a group to the right and a row of adjacent marks to the left."""
    pieces = separate(image) if detach else ink.pieces(image)
    ans = {}
    for a in arrows:
        candidates = []
        for g in pieces:
            if detach and np.ptp(g[1]) > 110:
                g = g[:, abs(g[1] - a.y) < 41]
                if g.shape[1] < 100:
                    continue
            x, y = point(g)
            if not (16 <= ink.span(g) <= 135 and 14 <= np.ptp(g[1]) + 1 <= 148):
                continue
            if any(abs(x - b.x) < b.w * 0.52 and abs(y - b.y) < 27 for b in arrows):
                continue
            candidates.append((g, x, y))
        groups = []
        for direction in (-1, 1):
            end = a.x + direction * a.w / 2
            last = a.x
            base = a.y
            found = []
            while True:
                options = []
                for g, x, y in candidates:
                    distance = (x - last) * direction
                    gap = (x - end) * direction - ink.span(g) / 2
                    if (
                        distance < 22
                        or abs(y - base) > 43
                        or gap < -32
                        or gap > (120 if not found else 55)
                    ):
                        continue
                    if any(
                        last * direction < b.x * direction < x * direction
                        and abs(b.y - base) < 36
                        for b in arrows
                    ):
                        continue
                    options.append((distance + 1.5 * abs(y - base), g, x))
                if not options:
                    break
                _, g, last = min(options, key=lambda v: v[0])
                found.append(g)
                end = last + direction * ink.span(g) / 2
                base = (a.y + np.median(g[1])) / 2
                if direction == 1:
                    break
            groups.append(found[::-1])
        ans[a] = tuple(groups)
    return ans
