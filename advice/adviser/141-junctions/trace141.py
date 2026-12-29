"""Look for short strokes after retaining ink along near-horizontal lines."""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "140-endpoints"))
import ends140 as e

OPEN = "opened"
BOTH = "both"
POS = "positive140"
PLUS = "positive141"


def kernel(rise, length=31, thickness=1):
    """Symmetric straight line of a given total rise, with odd pixel dimensions."""
    if length < 3 or length % 2 == 0 or thickness < 1 or thickness % 2 == 0 or rise % 2:
        raise ValueError("use odd size and even rise")
    xs = np.arange(length) - (length - 1) // 2
    ys = np.rint(xs * rise / (length - 1)).astype(int) + abs(rise) // 2
    shape = np.zeros((abs(rise) + thickness, length), np.uint8)
    for i in range(thickness):
        shape[ys + i, np.arange(length)] = 1
    return shape


LINES = [kernel(rise) for rise in (-8, -4, 0, 4, 8)]


def horizontal(mask, lines=LINES):
    """A pixel survives if at least one complete line through it fits in the ink."""
    out = np.zeros_like(mask)
    for line in lines:
        kept = cv2.morphologyEx(
            mask, cv2.MORPH_OPEN, line, borderType=cv2.BORDER_CONSTANT, borderValue=0
        )
        np.maximum(out, kept, out=out)
    return out


def find(mask, points):
    """Study 140 geometry, retaining the winning component ID for each letter."""
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    x, y, w, h, area = stats.T
    valid = (w >= 14) & (w <= 90) & (h <= 20) & (2 * w >= 5 * h) & (area >= 28)
    valid[0] = False
    ids = np.flatnonzero(valid)
    u, v = x[ids] + (w[ids] - 1) / 2, y[ids] + (h[ids] - 1) / 2
    result = {}
    for k, (a, b) in points.items():
        dx, dy = u - a, b - v
        keep = (np.abs(dx) <= 44) & (dy >= 10) & (dy <= 54)
        if not keep.any():
            result[k] = (0.0, 0)
            continue
        dist = (dx / 26) ** 2 + ((dy - 30) / 14) ** 2 + ((w[ids] - 44) / 24) ** 2
        j = np.where(keep, dist, np.inf).argmin()
        result[k] = (float(np.exp(-0.5 * dist[j])), int(ids[j]))
    return result, labels, stats


def reference_points():
    out = {}
    for line in (HERE / "probes.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        key, s, x, y = line.split()
        site = key, int(s)
        if site in out:
            raise ValueError("duplicate probe")
        out[site] = (int(x), int(y))
    return out


def masks(rgb):
    ink = e.reader.ink132
    darkness = ink.darkness(rgb)
    yield ink.ink_mask(darkness)
    for t in e.LEVELS:
        yield (darkness > t).astype(np.uint8)


def measure(sites, probes, lines=LINES):
    """Only the audit below accesses probes. Never feed them to find or to the model."""
    if not {p for p, _, _ in sites.values()} <= set(range(47, 52)):
        raise ValueError("unplanned page")
    ink = e.reader.ink132
    cv2.setNumThreads(1)
    manifest = json.loads((ink.ROOT / "annotations/pages_manifest.json").read_text())
    values = {k: np.zeros(2) for k in sites}
    heights = {}
    hits = {k: np.zeros(2, dtype=int) for k in probes}
    for p in sorted({p for p, _, _ in sites.values()}):
        rec = next(r for r in manifest if r["page"] == p)
        points = {k: (x * 2, y * 2) for k, (page, x, y) in sites.items() if page == p}
        for level, mask in enumerate(masks(ink.from_original(rec))):
            for j, im in enumerate((mask, horizontal(mask, lines))):
                winners, labels, stats = find(im, points)
                for k, (value, _) in winners.items():
                    values[k][j] += value
                # Audit after scoring. Background is never a hit.
                for k in points.keys() & probes.keys():
                    x, y = probes[k]
                    idx = labels[y, x]
                    if j == 0 and level == 0:
                        if not idx:
                            raise ValueError(f"Missing ink at {k}")
                        heights[k] = int(stats[idx, cv2.CC_STAT_HEIGHT])
                    if idx and idx == winners[k][1]:
                        hits[k][j] += 1
    return {k: v / (1 + len(e.LEVELS)) for k, v in values.items()}, heights, hits


def design(x, extra):
    return {
        e.BASE: x,
        e.FULL: np.column_stack((x, extra[:, 0])),
        OPEN: np.column_stack((x, extra[:, 1])),
        BOTH: np.column_stack((x, extra)),
    }


def support(scores, extra):
    base = scores[e.BASE]
    positive = np.where(extra[:, 0] > 0, np.maximum(base, scores[e.FULL]), base)
    plus = np.where(extra[:, 1] > 0, np.maximum(positive, scores[OPEN]), positive)
    return scores | {POS: positive, PLUS: plus}


def collect(lines=LINES):
    coords, labels, _ = e.reader.logic132.read()
    skeleton = {k: s.upper() for k, s in labels.items()}
    slots, x, photos, graph = e.reader.inputs(coords, skeleton)
    sites = {(k, s): e.point(coords[k], skeleton[k], s) for k, s in slots}
    table = e.lists.locations()
    idx, other, z = e.list_inputs(table)
    more = [(list(table)[i // 2], i % 2) for i in idx]
    sites.update(zip(more, other, strict=True))
    values, heights, hits = measure(sites, reference_points(), lines)

    y = np.array([int(e.terms(labels[k])[s].islower()) for k, s in slots])
    extra = np.array([values[k] for k in slots])
    right = np.array([values[k] for k in more])
    src = design(x, extra)
    dst = design(z, right)
    scores = support({k: e.reader.oof(a, y, photos) for k, a in src.items()}, extra)
    trials = {k: e.transfer(a, y, photos, dst[k], idx) for k, a in src.items()}
    aligned = np.zeros((44, 2))
    aligned[idx] = right
    trials = support(trials, aligned)
    replay = e.Replay(
        skeleton, slots, photos, graph, y, scores, table, trials, extra, src
    )
    return replay, values, heights, hits
