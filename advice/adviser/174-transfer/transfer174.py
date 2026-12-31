"""Transfer the study 173 retry to page endings and numerals in formulas."""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "173-examples"))
import study173 as a
from geometry import load_rgb

ink, s = a.ink, a.s
SHIFTS = list(s.SHIFTS)
CENTER = SHIFTS.index((0, 0))
FLAGGED = (12, 48, 62)


def inventory(photos):
    excluded = {photos[p] for p in (29, 30, 35, 39, 40)}
    expected = [
        p
        for p in sorted(photos)
        if p >= 10 and p % 10 in (2, 4, 8) and photos[p] not in excluded
    ]
    marks = []
    for line in (HERE / "boxes.tsv").read_text().splitlines()[1:]:
        p, name, d, *box = line.split()
        marks.append(a.Mark(int(p), name, tuple(map(int, box)), int(d)))
    if [r.page for r in marks if r.name == "end"] != expected or any(
        r.digit != r.page % 10 for r in marks if r.name == "end"
    ):
        raise ValueError("check endings")
    matrix = HERE.parent / "162-count" / "matrix.tsv"
    for line in matrix.read_text().splitlines():
        p, row, d, *box = map(int, line.split())
        if d == 2:
            marks.append(a.Mark(p, f"{row:02}", tuple(box), d))
    if any(photos[r.page] in excluded for r in marks) or photos[29] == photos[35]:
        raise ValueError("unexpected photo overlap")
    return marks


def inputs():
    """Read whole development masks, then keep the number strips for page ends."""
    cv2.setNumThreads(1)
    photos = ink.f.pages()
    marks = inventory(photos)
    endings = {r.page for r in marks if r.name == "end"}
    needed = {r.page for r in marks} | {29, 35}
    pages = {}
    for rec in json.loads((ink.f.ROOT / "annotations/pages_manifest.json").read_text()):
        p = rec["page"]
        if p not in needed:
            continue
        if photos[p] != rec["photo"] or p in pages:
            raise ValueError("unexpected photo")
        if p in (48, 62):
            rgb = load_rgb(ink.f.ROOT / "photos/PB-Lect29-30" / rec["photo"])
        else:
            rgb = ink.from_original(rec)
        mask = ink.ink_mask(ink.darkness(rgb))
        pages[p] = mask[:300, :800].copy() if p in endings else mask
    if set(pages) != needed:
        raise ValueError("missing photo")
    return marks, pages


def crops(marks, pages):
    for r in marks:
        l, t, u, v = r.box
        image = pages[r.page]
        if not (0 <= l < u <= image.shape[1] and 0 <= t < v <= image.shape[0]):
            raise ValueError("missing digit")
        pad = max(u - l, v - t) + 2
        image = np.pad(image, pad)
        box = tuple(z + pad for z in r.box)
        for shift in SHIFTS:
            yield s.views(image, box, shift)[0][1]


def examples(pages):
    donors = [d for d in a.inventory() if d.name.startswith(("29.20", "29.21"))]
    if len(donors) != 5:
        raise ValueError("check examples")
    return a.examples(pages, donors[0])[:3] + [
        s.x.tight(pages[29], d.box, shift) for d in donors for shift in SHIFTS
    ]


def read(samples, refs):
    """Neither query positions nor labels enter the reader."""
    scores = a.scores(samples, refs)
    base = scores[:, :, :3]
    original = a.vote(base)
    # Keep the five distinct source marks separate. Each has 25 placements.
    added = []
    for extra in scores[:, :, 3:].transpose(2, 0, 1):
        values = base.copy()
        values[:, :, 0] = np.maximum(values[:, :, 0], extra)
        added.append(a.vote(values) == 2)
    votes = np.stack(added, axis=1).reshape(len(samples), 5, len(SHIFTS))
    return (
        original.reshape(-1, len(SHIFTS)),
        votes.reshape(-1, len(SHIFTS), 5, len(SHIFTS)),
    )


def support(votes):
    return (
        votes.all(axis=-1).sum(axis=-1),
        votes[:, :, :, CENTER].sum(axis=-1),
        votes.any(axis=-1).sum(axis=-1),
    )


def retry(old, counts, k=2):
    return np.where((old == 0) & (counts >= k), 2, old)


def report(marks, old, votes):
    lo, mid, hi = support(votes)
    truth = np.array([r.digit for r in marks])[:, None]
    for name, mask in (
        ("ends", [r.name == "end" for r in marks]),
        ("unflagged ends", [r.name == "end" and r.page not in FLAGGED for r in marks]),
        ("formulas", [r.name != "end" for r in marks]),
    ):
        print(name)
        for col in (slice(CENTER, CENTER + 1), slice(None)):
            y, base = truth[mask], old[mask, col]
            print("placements", base.shape[1], "base rows by digit, calls 2 4 8 pass")
            for d in (2, 4, 8):
                if (y == d).any():
                    print(d, *a.counts(base[y[:, 0] == d]))
            print("retry, gained, harmed (placements then distinct marks)")
            for label, count, k in (
                ("all", mid, 0),
                ("one", mid, 1),
                ("two", mid, 2),
                ("min", lo, 2),
                ("max", hi, 2),
            ):
                ans = retry(base, count[mask, col], k)
                gained = (base == 0) & (ans == 2) & (y == 2)
                harmed = (base == 0) & (ans == 2) & (y != 2)
                print(
                    label,
                    gained.sum(),
                    harmed.sum(),
                    gained.any(axis=1).sum(),
                    harmed.any(axis=1).sum(),
                )
    print(
        "Per mark: page, position, left, digit, center, base counts, retries (min center max)"
    )
    for i, r in enumerate(marks):
        print(
            r.page,
            r.name,
            r.box[0],
            r.digit,
            old[i, CENTER],
            *a.counts(old[i]),
            *[np.sum((old[i] == 0) & (v[i] >= 2)) for v in (lo, mid, hi)],
        )


if __name__ == "__main__":
    marks, pages = inputs()
    report(marks, *read(list(crops(marks, pages)), examples(pages)))
