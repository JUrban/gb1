"""Compare 160's subscript readers on manuscript page numbers."""

import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "160-terminal"))
import index160 as x
import page160 as study

METHODS = ("whole", "cos", "loop")
SOURCES = (35, 38, 39, 40)


def pages(photos):
    return tuple(p for p in sorted(photos) if p >= 10 and p % 10 <= 1)


def coords(filename):
    rows = [
        tuple(map(int, line.split()))
        for line in (HERE / filename).read_text().splitlines()
    ]
    if len({row[0] for row in rows}) != len(rows):
        raise ValueError("duplicate page")
    return {p: box for p, *box in rows}


def masks(photos):
    """Threshold whole leaves before taking the number strips."""
    cv2.setNumThreads(1)
    targets = pages(photos)
    records = json.loads((x.f.ROOT / "annotations/pages_manifest.json").read_text())
    images = {}
    for rec in records:
        p = rec["page"]
        if p not in targets and p not in SOURCES:
            continue
        if rec["photo"] != photos[p]:
            raise ValueError("unexpected photo")
        mask = x.ink.ink_mask(x.ink.darkness(x.ink.from_original(rec)))
        images[p] = mask if p in SOURCES else mask[:180].copy()
    return images


def folios(images, photos, clean):
    boxes = coords("boxes.tsv")
    if tuple(boxes) != pages(photos):
        raise ValueError("check development split")
    cuts = coords("corners.tsv") if clean else {}
    out = {}
    for p, (a, b, u, v) in boxes.items():
        strip = np.pad(images[p][:180], 2)
        if p in cuts:
            i, j = cuts[p]
            strip[j + 2 :, i + 2 :] = 0
        out[p] = (strip, (a + 2, b + 2, u + 2, v + 2))
    return out


def resize(patch):
    h, w = patch.shape
    reduced = cv2.resize(patch, (round(w * 30 / h), 30), interpolation=cv2.INTER_AREA)
    b = np.where(reduced >= 128, 255, 0).astype(np.uint8)
    return x.tight(b, (0, 0, b.shape[1], 30), (0, 0))


def gallery(samples, photos, shift, keep):
    """Give each target photo an independent gallery of single subscripts."""
    vecs = np.stack([x.feature(x.tight(im, b, shift), keep) for _, _, im, b in samples])
    labels = np.array([v for _, v, _, _ in samples])
    sources = np.array([ph for ph, _, _, _ in samples])
    out = {}
    for name in {photos[p] for p in (*pages(photos), 35)}:
        use = sources != name
        out[name] = x.contrast(vecs[use], labels[use])
    return out


def read(patches, examples, galleries, keep):
    whole = np.stack([x.feature(a, keep) for a in patches]) @ examples.T
    votes = {
        "loop": [x.loop(a) for a in patches],
        "cos": [
            x.vote(*(g @ x.feature(a, keep, True)))
            for a, g in zip(patches, galleries, strict=True)
        ],
    }
    return {"whole": whole, **{k: x.order(whole, v) for k, v in votes.items()}}


def counts(pages, pred):
    """Return correct zeros, ones and complete pairs."""
    good = {p for p, d in zip(pages, pred, strict=True) if p % 10 == d}
    return np.array(
        [
            sum(p % 10 == 0 for p in good),
            sum(p % 10 == 1 for p in good),
            sum(p % 10 == 0 and p + 1 in good for p in good),
        ]
    )


def trial(images, photos, samples, book, shift, small, keep):
    nums = tuple(book)
    boxes = x.r.boxes()
    lib = gallery(samples, photos, shift, keep)
    patches = [x.tight(im, b, shift) for im, b in book.values()]
    if small:
        patches = [resize(a) for a in patches]
    examples = np.stack(
        [x.r.digits.feature(images[35], b, shift, keep) for b in boxes[:11]]
    )
    gs = [lib[photos[p]] for p in nums]
    scores = read(patches, examples, gs, keep)
    # Apply each reader to all 14 references exactly as in 160.
    targets = [x.tight(images[35], b, shift) for b in boxes[11:]]
    page = read(targets, examples, [lib[photos[35]]] * len(targets), keep)

    for k in METHODS:
        page[k][[4, 13]] = scores[k][:2]
    targets[4], targets[13] = patches[:2]
    return scores, page, targets


def run(images, photos, samples, clean, small, keep):
    book = folios(images, photos, clean)
    nums = tuple(book)
    if nums[:2] != (10, 11) or any(photos[p] == photos[35] for p in nums):
        raise ValueError("check evaluation photographs")
    key = x.r.l.reference()
    hits = {k: np.zeros(3, dtype=int) for k in METHODS}
    perf = {k: Counter() for k in METHODS}
    loop_errors = Counter()
    for shift in x.r.SHIFTS:
        scores, page, _ = trial(images, photos, samples, book, shift, small, keep)
        for k in METHODS:
            pred = [x.vote(*row[9:]) for row in scores[k]]
            now = counts(nums, pred)
            if k == "loop":
                loop_errors.update(
                    p for p, v in zip(nums, pred, strict=True) if v != p % 10
                )
            hits[k] += now
            s = page[k]
            obs = study.observe(s, key)
            perf[k].update(obs)
            if shift == (0, 0):
                misses = [p for p, v in zip(nums, pred, strict=True) if p % 10 != v]
                print(
                    k,
                    "center",
                    *now,
                    "miss",
                    misses,
                    "single winners",
                    1 + scores[k][:2].argmax(axis=1),
                    "real",
                    x.c.verdict(s),
                    "intact",
                    [x.c.verdict(a) for a in x.c.controls(s)],
                )
    for k in METHODS:
        print(
            k,
            "all",
            *hits[k],
            "real,false,10→11,11→10",
            *[perf[k][z] for z in ("real", "false", "hit19", "hit22")],
        )
    print("loop mistakes", loop_errors)
    return hits, perf


def inputs():
    photos = x.f.pages()
    images = masks(photos)
    samples = [(photos[p], v, images[p], b) for p, _, v, *b in x.marks() if v < 10]
    return images, photos, samples


if __name__ == "__main__":
    data = inputs()
    ids = pages(data[1])
    print("always 1", counts(ids, [1] * len(ids)))
    for clean, small, keep in product((False, True), repeat=3):
        print("remove dots, reduce, keep aspect", clean, small, keep)
        run(*data, clean, small, keep)
