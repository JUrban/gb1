"""Select from page 40 using only the six page endings. See plan.md."""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "180-bend"))
import bend180 as b

c, m = b.c, b.f.m
PAGES = (22, 32, 42, 72, 102, 122)
TOL = 1e-10


def references():
    """Use the same number strips and centered crops as 174 and 175."""
    cv2.setNumThreads(1)
    t = c.t
    photos = t.ink.f.pages()
    records = json.loads((t.ink.f.ROOT / "annotations/pages_manifest.json").read_text())
    pages = {}
    wanted = {40, *PAGES}
    for rec in records:
        p = rec["page"]
        if p not in wanted:
            continue
        if photos[p] != rec["photo"] or p in pages:
            raise ValueError("check development photograph")
        mask = t.ink.ink_mask(t.ink.darkness(t.ink.from_original(rec)))
        pages[p] = mask if p == 40 else mask[:300, :800].copy()
    if set(pages) != wanted or len({photos[p] for p in pages}) != len(wanted):
        raise ValueError("need seven distinct photographs")
    marks = [
        r
        for r in t.inventory(photos)
        if r.page in PAGES and r.name == "end" and r.digit == 2
    ]
    if tuple(r.page for r in marks) != PAGES:
        raise ValueError("check page number inventory")
    ends = list(t.crops(marks, pages))[m.CENTER :: c.N]
    refs = {
        name: t.s.views(pages[40], box, (0, 0))[0][1]
        for name, box in b.f.names_boxes().items()
    }
    return ends, refs


def select(ends, refs):
    """Return scores and first tied maxima, original then reflected."""
    queries = ends + [np.fliplr(x).copy() for x in ends]
    means = (
        c.a.scores(queries, list(refs.values()))
        .mean(0)
        .reshape(2, len(ends), len(refs))
    )
    winners = (means >= means.max(-1, keepdims=True) - TOL).argmax(-1)
    return means, winners


if __name__ == "__main__":
    ends, refs = references()
    scores, winners = select(ends, refs)
    print("Columns", *refs)
    for label, values, indices in zip(
        ("original", "reflected"), scores, winners, strict=True
    ):
        for page, row, i in zip(PAGES, values, indices, strict=True):
            print(label, page, row.round(5), "pick", list(refs)[i])
