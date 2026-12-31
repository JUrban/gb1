"""Read page 35 with four treatments of ink crossing the query rectangle."""

import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "166-reader"))
import packet166 as p
import read166 as r

x, n = p.x, p.n
SHIFTS = x.r.SHIFTS
MODES = ("Box", "Small", "Outside", "Complete")


def trim(a):
    i, j = np.nonzero(a)
    if not i.size:
        raise ValueError("empty box")
    return a[i.min() : i.max() + 1, j.min() : j.max() + 1].copy()


def components(mask):
    count, ids = cv2.connectedComponents(mask, connectivity=8)
    return ids, np.bincount(ids.ravel(), minlength=count)


def views(image, box, shift):
    dx, dy = shift
    l, t, u, v = box
    w, h = u - l, v - t
    a, b = l + dx, t + dy
    pad = max(w, h)
    if (
        a < pad
        or b < pad
        or a + w + pad > image.shape[1]
        or b + h + pad > image.shape[0]
    ):
        raise ValueError("missing surrounding ink")
    field = image[b - pad : b + h + pad, a - pad : a + w + pad]
    inside = np.s_[pad : pad + h, pad : pad + w]
    crop = field[inside]
    box_view = trim(crop)

    ids, areas = components(crop)
    large = 10 * areas >= areas[1:].max()
    large[0] = False
    small = trim(crop * large[ids])

    ids, areas = components(field)
    overlap = np.bincount(ids[inside].ravel(), minlength=len(areas))
    own = 2 * overlap > areas
    own[0] = False
    if not own.any():
        return (box_view, small, box_view, box_view), True
    selected = field * own[ids]
    return (box_view, small, trim(selected[inside]), trim(selected)), False


def queries(image, boxes, shift):
    samples, fallbacks = zip(*(views(image, b, shift) for b in boxes), strict=True)
    return list(zip(*samples, strict=True)), sum(fallbacks)


def features(masks, keep):
    return np.stack([x.feature(m, keep) for m in masks])


def matrices(image, shift, variants, keep):
    gallery = features([x.tight(image, b, shift) for b in x.r.boxes()[:11]], keep)
    return np.stack(
        [
            x.order(features(masks, keep) @ gallery.T, [x.loop(m) for m in masks])
            for masks in variants
        ]
    )


def rank(mats, ids):
    scores = mats[:, ids, n.q.PAGES - 1].sum(axis=-1)
    best = scores.max(axis=1, keepdims=True)
    if np.any((scores >= best - n.TOL).sum(axis=1) != 1):
        raise ValueError("tied reading")
    return n.q.PAGES[scores.argmax(axis=1)]


def agreement(variants, galleries):
    return np.array(
        [
            [[r.nearest(g, r.vector(m)) for g in galleries] for m in masks]
            for masks in variants
        ]
    )


def proof(image):
    refs = [x.tight(image, b, p.CENTER) for b in x.r.boxes()[:11]] + p.folios()
    galleries = np.stack([r.vector(m) for m in refs]).reshape(2, 11, -1)
    cases = list(n.cases())
    totals = {g: np.zeros((2, len(SHIFTS), len(MODES), 3)) for g, _, _, _ in cases}
    errors = Counter()
    readings = []
    skipped = 0
    for i, sh in enumerate(SHIFTS):
        variants, fallbacks = queries(image, x.r.boxes()[11:], sh)
        skipped += fallbacks
        readings.append(agreement(variants, galleries))
        for k in range(2):
            mats = matrices(image, sh, variants, bool(k))
            for group, ids, key, w in cases:
                pages = rank(mats, ids)
                hits = (pages == key).all(axis=1)
                flags = np.stack([hits, hits & ~hits[0], ~hits & hits[0]], axis=1)
                totals[group][k, i] += flags * (w if group == "changed" else 1)
                for m in np.flatnonzero(~hits):
                    diff = tuple(
                        (int(ids[j]), int(pages[m, j]))
                        for j in np.flatnonzero(pages[m] != key)
                    )
                    errors[group, k, MODES[m], diff] += w / len(SHIFTS)
    return totals, errors, np.array(readings), skipped


def report(result):
    totals, errors, votes, skipped = result
    print("box fallbacks on 350 placements", skipped)
    print("hits, gains, losses vs Box. Intact and actual sum over settings.")
    for k in range(2):
        for m, name in enumerate(MODES):
            changed = totals["changed"][k, :, m]
            print(
                "keep",
                bool(k),
                name,
                "changed",
                changed.mean(axis=0).round(5),
                "center",
                changed[SHIFTS.index(p.CENTER)].round(5),
                "intact",
                totals["intact"][k, :, m].sum(axis=0),
                "actual",
                totals["actual"][k, :, m].sum(axis=0),
            )
            print(
                "changed points lost by source slot and predicted value",
                {
                    diff: round(w, 4)
                    for (group, z, mode, diff), w in errors.items()
                    if group == "changed" and z == k and mode == name
                },
            )
    for m, name in enumerate(MODES):
        d, f = votes[:, m].transpose(2, 0, 1)
        same = (d == f) & (d != 0)
        print(
            name,
            "definitions, folios, agreed correct, agreed wrong, pass by zero-based slot",
        )
        rows = np.stack(
            [
                d == n.p.REAL,
                f == n.p.REAL,
                same & (d == n.p.REAL),
                same & (d != n.p.REAL),
                ~same,
            ],
            axis=-1,
        ).sum(axis=0)
        print("all", rows.sum(axis=0))
        for j in (0, 7, 12, 9, 4, 13):
            print(j, rows[j])


if __name__ == "__main__":
    cv2.setNumThreads(1)
    report(proof(x.r.mask()))
