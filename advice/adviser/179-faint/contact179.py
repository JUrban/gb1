"""Exploratory check for contact with the fraction bar just outside 40.03."""

import numpy as np

import faint179 as f


def above(mask, box):
    """Follow the main stroke from the lower half in a 12-row taller window."""
    x, y, u, v = box
    ids, sizes = f.c.t.s.components(mask[y - 12 : v, x:u])
    tail = ids[12 + (v - y) // 2 :]
    counts = np.bincount(tail.ravel(), minlength=len(sizes))
    label = counts[1:].argmax() + 1
    if not counts[label]:
        raise ValueError("no lower stroke")
    return int(np.count_nonzero(ids[12] == label)), int(
        np.count_nonzero(ids[:12] == label)
    )


def report(dark, high):
    boxes = f.names_boxes()
    print(
        "scale, main stroke pixels on first row and in 12 rows above, first and second 2"
    )
    for k in f.SCALES:
        mask = f.ink.ink_mask(dark, hi=high * k)
        print(k, *(above(mask, boxes[name]) for name in ("40.03a", "40.03b")))


if __name__ == "__main__":
    report(*f.reference_page())
