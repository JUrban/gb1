"""Test the same four views on agreed fractions, using only local ink."""

import sys
from itertools import product

import cv2
import numpy as np

import strokes167 as s

sys.path.insert(0, str(s.HERE.parent / "158-index"))
import read158 as f

CLEAR = list(f.CLEAR)


def targets():
    _, top = f.boxes()
    bottom = [
        tuple(map(int, line.split()[1:]))
        for line in (f.t.HERE / "digits.tsv").read_text().splitlines()
    ]
    return [table[j] for table in (top, bottom) for j in CLEAR]


def galleries(image, keep):
    boxes, _ = f.boxes()
    keys = sorted(boxes)
    bank = s.features([s.x.tight(image, boxes[k], (0, 0)) for k in keys], keep)
    choices = [[i for i, k in enumerate(keys) if k[1] == d] for d in f.DIGITS]
    selected = list(product(*choices))
    if len(selected) != 72:
        raise ValueError("gallery inventory")
    index = np.zeros((len(selected), 9), dtype=int)
    index[:, f.DIGITS] = selected
    return bank, index


def scores(variants, gallery, keep):
    bank, index = gallery
    top, bottom = np.split(
        np.stack([s.features(m, keep) for m in variants]) @ bank.T, 2, axis=1
    )
    # For every mark, sum the two similarities for each of seven possible fractions.
    return top[:, :, index[:, f.NUMS[1:]]] + bottom[:, :, index[:, f.DENS[1:]]]


def transfer(images):
    banks = [galleries(images[39], k) for k in (False, True)]
    boxes = targets()
    key = f.reference()[CLEAR]
    hits = []
    skipped = 0
    for sh in s.SHIFTS:
        variants, fallbacks = s.queries(images[40], boxes, sh)
        skipped += fallbacks
        cells = []
        for k, bank in enumerate(banks):
            a = scores(variants, bank, bool(k))
            if ((a >= a.max(axis=-1, keepdims=True) - 1e-10).sum(axis=-1) != 1).any():
                raise ValueError("tied fraction")
            cells.append((1 + a.argmax(axis=-1)) == key[:, None])
        hits.append(cells)
    # shift, resizing, crop method, agreed fraction, gallery
    return np.array(hits), skipped


def report(result):
    hits, skipped = result
    print("box fallbacks on", len(targets()) * len(s.SHIFTS), "placements", skipped)
    for k in range(2):
        raw = hits[:, k, 0]
        for m, mode in enumerate(s.MODES):
            correct = hits[:, k, m]
            by_shift = correct.sum(axis=1).mean(axis=-1)
            change = correct.astype(int) - raw.astype(int)
            net = change.sum(axis=(0, 2))
            print(
                "keep",
                bool(k),
                mode,
                "center / mean / gained / lost",
                np.round(
                    [
                        by_shift[s.SHIFTS.index((0, 0))],
                        by_shift.mean(),
                        (change > 0).sum(axis=1).mean(),
                        (change < 0).sum(axis=1).mean(),
                    ],
                    5,
                ),
            )
            print(
                "net by position, 1-based, in 25 x 72 settings",
                {CLEAR[j] + 1: int(net[j]) for j in np.flatnonzero(net)},
            )


if __name__ == "__main__":
    cv2.setNumThreads(1)
    report(transfer(f.d.l.masks()))
