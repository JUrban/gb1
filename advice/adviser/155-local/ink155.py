"""Letter shapes on rectified 1929/30 development photographs."""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ("154-links", "14-reread")]
from geometry import from_original
from ink import darkness, ink_mask
from layout154 import f


def photos():
    allowed = f.pages()
    records = json.loads((f.ROOT / "annotations/pages_manifest.json").read_text())
    chosen = {r["page"]: r for r in records if 31 <= r["page"] <= 35}
    if set(chosen) != set(range(31, 36)) or any(
        allowed[p] != r["photo"] for p, r in chosen.items()
    ):
        raise ValueError("development pages changed")
    cv2.setNumThreads(1)
    return {p: ink_mask(darkness(from_original(r))) for p, r in chosen.items()}


def locations(panels, layout):
    rects = {}
    for line in (HERE / "left.tsv").read_text().splitlines():
        label, *bounds = line.split()
        addr = tuple(map(int, label.split(".")))
        if addr in rects or len(bounds) != 4:
            raise ValueError("unexpected left side")
        rects[addr] = tuple(map(int, bounds))
    points = {(33, 2): (905, 128)}
    major = {}
    rows = iter((HERE.parent / "154-links/points.tsv").read_text().splitlines())
    for b in panels:
        width = layout[b.page, b.lower].width
        last = []
        for i in range(len(b.upper) + width):
            label, n, x, y = next(rows).split()
            if label != b.address or int(n) != i + 1:
                raise ValueError("term order changed")
            if i < len(b.upper):
                points[b.page, b.upper[i]] = int(x), int(y)
            else:
                last.append((int(x), int(y)))
        major[b.address] = last
    if next(rows, None) is not None:
        raise ValueError("extra terms")
    return rects, points, major


def pieces(tile):
    n, labels, stats, _ = cv2.connectedComponentsWithStats(tile, connectivity=8)
    result = []
    for i in range(1, n):
        x, y, w, h, area = map(int, stats[i])
        if area >= 50 and min(w, h) >= 6:
            yy, xx = np.where(labels[y : y + h, x : x + w] == i)
            result.append(np.stack([xx + x, yy + y]))
    return sorted(result, key=center)


def center(group):
    return (group[0].max() + group[0].min()) / 2


def span(group):
    return int(np.ptp(group[0])) + 1


def divide(groups, k):
    """Adjust to k shapes, without cutting a component unless necessary."""
    parts = list(groups)
    if not parts or k < 1:
        return []
    while len(parts) > k:
        i = min(
            range(len(parts) - 1), key=lambda j: center(parts[j + 1]) - center(parts[j])
        )
        parts[i : i + 2] = [np.hstack(parts[i : i + 2])]
    while len(parts) < k:
        i = max(range(len(parts)), key=lambda j: span(parts[j]))
        g = parts[i]
        x = g[0] - g[0].min()
        w = span(g)
        if w < 2:
            return []
        hist = np.bincount(x)
        cut = min(
            range(max(1, w // 3), min(w, 2 * w // 3 + 1)),
            key=lambda j: (hist[j - 1] + hist[j], abs(2 * j - w)),
        )
        parts[i : i + 1] = [g[:, x < cut], g[:, x >= cut]]
    return sorted(parts, key=center)


def shape(group):
    x, y = group - group.min(axis=1, keepdims=True)
    w, h = int(x.max()) + 1, int(y.max()) + 1
    a = np.zeros((h, w), dtype=np.float64)
    a[y, x] = 1
    if max(w, h) > 96:
        scale = 96 / max(w, h)
        a = cv2.resize(
            a,
            (max(1, round(w * scale)), max(1, round(h * scale))),
            interpolation=cv2.INTER_AREA,
        )
        h, w = a.shape
    u, v = (96 - w) // 2, (96 - h) // 2
    out = np.zeros((96, 96), dtype=np.float64)
    out[v : v + h, u : u + w] = a
    out = cv2.GaussianBlur(out, (0, 0), 3, borderType=cv2.BORDER_CONSTANT)
    return out.ravel() / np.linalg.norm(out)


def window(im, point):
    x, y = point
    tile = im[y - 48 : y + 48, x - 32 : x + 32]
    if tile.shape != (96, 64):
        raise ValueError("truncated window")
    groups = pieces(tile)
    return shape(np.hstack(groups)) if groups else None


def extract(images, rects, dx):
    out = {}
    for addr, (x, y, u, v) in rects.items():
        tile = images[addr[0]][y:v, x + dx : u + dx]
        if tile.shape != (v - y, u - x):
            raise ValueError("truncated rectangle")
        out[addr] = pieces(tile)
    return out
