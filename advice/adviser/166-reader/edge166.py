"""After scoring, separate the effect of seven pixels from re-trimming the crop."""

import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

import read166 as r
import score166 as s


def diagnose(folder):
    calls = s.load(folder)
    with np.load(folder / "cards.npz", allow_pickle=False) as z:
        cards = [z[k] for k in z.files]
    if r.digest(cards) != s.INPUT:
        raise ValueError("different packet")
    masks = [None] * len(s.p.order())
    for i, im in zip(s.p.order(), cards[r.BANK :], strict=True):
        masks[i] = im
    print("distinct masks", len({r.digest([m]) for m in masks}))
    galleries = np.stack([r.vector(im) for im in cards[: r.BANK]]).reshape(2, 11, -1)

    def read(m):
        v = r.vector(m)
        return tuple(r.nearest(g, v) for g in galleries)

    print("common errors by zero-based slot and predicted numeral")
    print(
        Counter(
            (j, int(d))
            for row in calls
            for j, (d, f, _) in enumerate(row)
            if d == f and d and d != s.n.p.REAL[j]
        )
    )
    print("first mark pairs", Counter(tuple(map(int, row[0, :2])) for row in calls))
    distinct = set()
    print("8 at dx=+2, shift / original / blanked / re-trimmed")
    for i, shift in enumerate(s.p.x.r.SHIFTS):
        if shift[0] != 2:
            continue
        m = masks[i * s.p.WIDTH + 7]
        _, ids, stats, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        (edge,) = [
            k
            for k, (x, _, w, _, area) in enumerate(stats)
            if k and x + w == m.shape[1] and area == 7
        ]
        blank = m.copy()
        blank[ids == edge] = 0
        trimmed = s.p.x.tight(blank, (0, 0, m.shape[1], m.shape[0]), (0, 0))
        original = read(m)
        if original != tuple(calls[i, 7, :2]):
            raise ValueError("source mismatch")
        if original == (10, 10):
            distinct.add(r.digest([m]))
        print(shift, original, read(blank), read(trimmed))
    print("distinct agreeing errors here", len(distinct))


if __name__ == "__main__":
    diagnose(Path(sys.argv[1]))
