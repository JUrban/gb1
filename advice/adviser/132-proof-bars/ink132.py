"""Find long strokes in the original photographs at the supplied centres."""

import json
import sys

import cv2
import numpy as np

from logic132 import HERE

sys.path.insert(0, str(HERE.parent / "14-reread"))
from geometry import ROOT, from_original
from ink import darkness, ink_mask


def mask(rec):
    a = ink_mask(darkness(from_original(rec)))
    h, w = (s // 2 for s in a.shape)
    return a[: 2 * h, : 2 * w].reshape(h, 2, w, 2).max(axis=(1, 3)) > 0


def evidence(ink, x, y):
    # Vectorize the search over offsets, slopes, columns and vertical tolerance.
    cols = np.arange(-45, 46)
    distance = np.arange(9, 36)[:, None, None]
    rise = np.rint(np.arange(-4, 5)[:, None] * cols / 50).astype(int)
    row = y - distance + rise
    hits = ink[row[..., None] + np.arange(-2, 3), x + cols[:, None]].any(axis=-1)
    return int(hits.sum(axis=-1).max())


def measure(coords):
    cv2.setNumThreads(1)
    pages = {r[0] for r in coords.values()}
    records = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    result = {}
    for rec in records:
        p = rec["page"]
        if p not in pages:
            continue
        if p not in {49, 50, 51}:
            raise ValueError("unplanned page")
        ink = mask(rec)
        for k, (q, x, y) in coords.items():
            if p == q:
                result[k] = evidence(ink, x, y)
    if result.keys() != coords.keys():
        raise ValueError("missing photograph")
    return result


def detected(hits):
    return {key for key, n in hits.items() if n >= 0.85 * 91}
