"""Build a private, unlabeled, shuffled packet of isolated development crops."""

import json
import os
import random
import sys
from pathlib import Path

import cv2
import numpy as np

import read166

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "165-numeral"))
import numeral165 as n

s, x = n.p.a.s, n.x
CENTER = (0, 0)
WIDTH = 14


def order():
    indices = list(range(WIDTH * len(x.r.SHIFTS)))
    random.Random(166).shuffle(indices)
    return indices


def folios():
    photos = x.f.pages()
    sources = {photos[p] for p in range(1, 12)}
    if len(sources) != 6 or sources.intersection(
        ph for p, ph in photos.items() if p > 11
    ):
        raise ValueError("check development photo split")
    bank = s.folio_bank(photos)
    boxes, cuts = s.f.coords("boxes.tsv"), s.f.coords("corners.tsv")
    pair = {}
    for rec in json.loads((x.f.ROOT / "annotations/pages_manifest.json").read_text()):
        p = rec["page"]
        if p not in (10, 11):
            continue
        if photos[p] != rec["photo"] or p in pair:
            raise ValueError("unexpected folio or photo")
        mask = x.ink.ink_mask(x.ink.darkness(x.ink.from_original(rec)))[:180]
        if p in cuts:
            i, j = cuts[p]
            mask[j:, i:] = 0
        pair[p] = x.tight(mask, boxes[p], CENTER).copy()
    return bank + [pair[10], pair[11]]


def packet():
    cv2.setNumThreads(1)
    image, boxes = x.r.mask(), x.r.boxes()
    bank = [x.tight(image, b, CENTER) for b in boxes[:11]] + folios()
    queries = [x.tight(image, b, shift) for shift in x.r.SHIFTS for b in boxes[11:]]
    if len(queries) != len(order()) or len(bank) != read166.BANK:
        raise ValueError("unexpected packet size")
    return bank + [queries[i] for i in order()]


if __name__ == "__main__":
    os.umask(0o077)
    cards = packet()
    print("input", read166.digest(cards))
    with (Path(sys.argv[1]) / "cards.npz").open("xb") as out:
        np.savez(out, *cards)
