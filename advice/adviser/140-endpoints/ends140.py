"""A short bar should have two nearby ends on the uncropped page."""

import json
import sys
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
for study in ("139-one-example", "134-cases", "133-joint"):
    sys.path.insert(0, str(HERE.parent / study))
import reader133 as reader
import score134 as lists
from joint133 import terms

BASE = "baseline"
FULL = "plus_full"
CUT = "plus_cut"
ENDS = "side_and_full"
LEVELS = (0.15, 0.25, 0.35, 0.45)


def boxes(mask):
    """8-connected boxes with plausible stroke geometry, in full-scale pixels."""
    stats = cv2.connectedComponentsWithStats(
        np.ascontiguousarray(mask, dtype=np.uint8), connectivity=8
    )[2][1:]
    x, y, w, h, area = stats.T
    keep = (w >= 14) & (w <= 90) & (h <= 20) & (2 * w >= 5 * h) & (area >= 28)
    return np.column_stack((x + (w - 1) / 2, y + (h - 1) / 2, w))[keep]


def match(candidates, x, y):
    u, v, w = candidates.T
    dx, dy = u - x, y - v
    keep = (np.abs(dx) <= 44) & (dy >= 10) & (dy <= 54)
    if not keep.any():
        return 0.0
    d = (dx[keep] / 26) ** 2 + ((dy[keep] - 30) / 14) ** 2 + ((w[keep] - 44) / 24) ** 2
    return float(np.exp(-0.5 * d.min()))


def measure(mask, points):
    """Full and artificially truncated scores. points use original pixel units."""
    full = boxes(mask)
    result = []
    for x, y in points:
        a, b = max(0, x - 36), min(mask.shape[1], x + 37)
        if b <= a:
            raise ValueError("off page")
        cut = boxes(mask[:, a:b])
        result.append((match(full, x, y), match(cut, x - a, y)))
    return np.array(result)


def endpoints(sites):
    """Return two columns per site, averaging over five binarizations."""
    ink = reader.ink132
    permitted = {47, 48, 49, 50, 51}
    manifest = json.loads((ink.ROOT / "annotations/pages_manifest.json").read_text())
    records = {v["page"]: v for v in manifest if v["page"] in permitted}
    if not {p for p, _, _ in sites} <= records.keys():
        raise ValueError("unexpected page")
    cv2.setNumThreads(1)
    out = np.zeros((len(sites), 2))
    for p in sorted({p for p, _, _ in sites}):
        idx = [i for i, s in enumerate(sites) if s[0] == p]
        pts = [(2 * sites[i][1], 2 * sites[i][2]) for i in idx]
        d = ink.darkness(ink.from_original(records[p]))
        acc = measure(ink.ink_mask(d), pts)
        for level in LEVELS:
            acc += measure(d > level, pts)
        out[idx] = acc / (1 + len(LEVELS))
    return out


def point(coord, form, side):
    p, x, y = coord
    offsets = (-43, 44) if form[1] == ">" or form[0] == "v" else (-27, 41)
    return p, x + offsets[side], y


def models(x, extra):
    return {
        BASE: x,
        FULL: np.column_stack((x, extra[:, 0])),
        CUT: np.column_stack((x, extra[:, 1])),
        ENDS: np.column_stack((x[:, 0], extra[:, 0])),
    }


def list_inputs(table):
    """Mirror study 134. The right M at 47.13d retains zero evidence."""
    ink = reader.ink132
    records = json.loads((ink.ROOT / "annotations/pages_manifest.json").read_text())
    masks = {r["page"]: ink.mask(r) for r in records if r["page"] in (47, 48)}
    idx, sites, features = [], [], []
    for i, (k, (p, x, y, form)) in enumerate(list(table.items())[:22]):
        for side in range(2):
            if (k, side) == ("47.13d", 1):
                continue
            site = point((p, x, y), form, side)
            idx.append(i * 2 + side)
            sites.append(site)
            features.append([side, *reader.strokes(masks[p], *site[1:])])
    return idx, sites, np.array(features)


def transfer(source, y, photos, target, idx):
    ids = reader.photograph_ids({p: (p, 0, 0) for p in range(47, 52)})
    train = photos == ids[50]
    if train.sum() != 58 or ids[50] != ids[51] or ids[50] in (ids[47], ids[48]):
        raise ValueError("wrong training photograph")
    out = np.zeros(44, dtype=np.int64)
    out[idx] = np.rint(
        reader.SCALE * reader.train_predict(source[train], y[train], target)
    )
    return out


class Replay(NamedTuple):
    skeleton: dict
    slots: list
    photos: np.ndarray
    graph: dict
    y: np.ndarray
    scores: dict
    table: dict
    trials: dict
    extra: np.ndarray
    src: dict


def collect():
    coords, labels, _ = reader.logic132.read()
    skeleton = {k: s.upper() for k, s in labels.items()}
    slots, x, photos, graph = reader.inputs(coords, skeleton)
    sites = [point(coords[k], skeleton[k], side) for k, side in slots]
    table = lists.locations()
    idx, others, z = list_inputs(table)
    extra = endpoints(sites + others)
    src = models(x, extra[: len(sites)])
    dst = models(z, extra[len(sites) :])
    y = np.array([int(terms(labels[k])[side].islower()) for k, side in slots])
    scores = {k: reader.oof(a, y, photos) for k, a in src.items()}
    trials = {k: transfer(a, y, photos, dst[k], idx) for k, a in src.items()}
    return Replay(
        skeleton,
        slots,
        photos,
        graph,
        y,
        scores,
        table,
        trials,
        extra[: len(sites)],
        src,
    )
