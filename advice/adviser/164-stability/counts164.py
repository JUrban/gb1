"""Isolated counts with an independently recentered 5 by 5 window."""

import json
import sys
from itertools import product
from pathlib import Path
from typing import NamedTuple
from unittest.mock import patch

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "163-second"))
import second163 as s
from geometry import load_rgb

t, x = s.t, s.x
SHIFTS = x.r.SHIFTS
GRID = tuple(product(range(-4, 5), repeat=2))
POLICIES = ("direct", "two", "unanimous", "unanimous-two")


class Mark(NamedTuple):
    group: str
    page: int
    size: int
    box: tuple


def marks(photos):
    """First 135 in 162 order, followed by pairs of a suffix and a whole."""
    for p, _, d, *box in t.records(t.HERE / "matrix.tsv"):
        yield Mark("matrix", p, 1 + int(d >= 10), tuple(box))
    for d, b in zip(sum(x.r.l.reference(), ()), x.r.boxes()[11:], strict=True):
        yield Mark("lists", 35, 1 + int(d >= 10), tuple(b))
    for p, row, d, *box in x.marks():
        if p == 35 and row in (17, 23):
            yield Mark("lists", p, 2, tuple(box))
        elif d < 10:
            yield Mark("singles", p, 1, tuple(box))
    for _, d, *box in t.records(t.HERE.parent / "158-index" / "preceding.tsv"):
        if d != 1:
            yield Mark("singles", 39, 1, tuple(box))
    for i, (_, *box) in enumerate(
        t.records(t.HERE.parent / "157-fractions" / "digits.tsv")
    ):
        if i in x.r.digits.t.AGREED:
            yield Mark("fractions", 40, 1, tuple(box))
    for p, b in s.f.coords("boxes.tsv").items():
        if p < 100:
            yield Mark("folios", p, 2, tuple(b))
    pairs = t.records(HERE / "pairs.tsv")
    if [r[0] for r in pairs] != [
        p for p in sorted(photos) if 10 <= p < 100 and p % 10 in (6, 9)
    ]:
        raise ValueError("check page inventory")
    for p, a, b, u, v, k in pairs:
        if not a < k < u:
            raise ValueError("bad suffix")
        yield Mark("new", p, 1, (k, b, u, v))
        yield Mark("new", p, 2, (a, b, u, v))


def inputs():
    cv2.setNumThreads(1)
    photos = x.f.pages()
    rows = list(marks(photos))
    need = {r.page for r in rows}
    images = {}
    for rec in json.loads((x.f.ROOT / "annotations/pages_manifest.json").read_text()):
        p = rec["page"]
        if p not in need:
            continue
        if photos[p] != rec["photo"] or p in images:
            raise ValueError("unexpected photograph")
        if p in (29, 56):
            rgb = load_rgb(x.f.ROOT / "photos/PB-Lect29-30" / rec["photo"])
        else:
            rgb = x.ink.from_original(rec)
        mask = x.ink.ink_mask(x.ink.darkness(rgb))
        bottom = max(r.box[3] for r in rows if r.page == p)
        images[p] = np.pad(mask[: bottom + 4], 4)
    bank = [crop(images, Mark("train", 35, 1, b), t.CENTER) for b in x.r.boxes()[:9]]
    return rows, images, bank + s.folio_bank(photos)


def crop(images, row, sh):
    return x.tight(images[row.page], tuple(c + 4 for c in row.box), sh)


def features(rows, images):
    return np.stack(
        [t.count.describe(crop(images, r, sh)) for sh in GRID for r in rows]
    )


def decisions(grid, shift):
    """Each row gets one decision per policy. Zero means pass."""
    dx, dy = shift
    window = grid[[GRID.index((dx + i, dy + j)) for i, j in SHIFTS]]
    one = grid[GRID.index(shift)]
    agree = np.where((window == one).all(axis=0), one, 0)
    return np.column_stack((one, one * (one == 2), agree, agree * (agree == 2)))


def predict(bank, feats, seed):
    with patch.object(t.count, "SEED", seed):
        model = t.count.fit(bank)
    return model.predict(feats).reshape(len(GRID), -1)


def isolated(rows, grid):
    pred = decisions(grid, t.CENTER)
    print("calls of two / passes", *POLICIES)
    for group in ("old", "matrix", "new"):
        for size in (1, 2):
            indices = [
                i
                for i, r in enumerate(rows)
                if r.size == size
                and (r.group != "new" if group == "old" else r.group == group)
            ]
            a = pred[indices]
            print(group, size, len(a), (a == 2).sum(axis=0), (a == 0).sum(axis=0))
    first = pred[135::2]
    whole = pred[136::2]
    print("both checks", ((first != 2) & (whole == 2)).sum(axis=0))
    for size in (1, 2):
        print(
            "new size",
            size,
            "two votes in 25",
            [
                (r.page, int((grid[[GRID.index(sh) for sh in SHIFTS], i] == 2).sum()))
                for i, r in enumerate(rows)
                if r.group == "new" and r.size == size
            ],
        )


def diagnose(rows, images, feats, grid):
    """Post hoc. How many distinct inputs do the 25 central votes represent?"""
    central = feats.reshape(len(GRID), len(rows), -1)[[GRID.index(sh) for sh in SHIFTS]]
    stable = decisions(grid, t.CENTER)[:, -1] == 2
    print(
        "diagnostic: page, group, distinct inputs, components at center, unanimous two"
    )
    distinct = []
    for i, r in enumerate(rows):
        n = len(np.unique(central[:, i], axis=0))
        distinct.append(n)
        if r.size == 1 and (r.group == "new" or r.page == 35):
            parts = (
                cv2.connectedComponents(crop(images, r, t.CENTER), connectivity=8)[0]
                - 1
            )
            print("input", r.page, r.group, n, parts, int(stable[i]))
    for new in (False, True):
        for size in (1, 2):
            use = np.array([(r.group == "new") == new and r.size == size for r in rows])
            same = use & (np.array(distinct) == 1)
            print(
                "summary: new, size, unchanged, called two among unchanged",
                new,
                size,
                sum(same),
                sum(same & stable),
            )
