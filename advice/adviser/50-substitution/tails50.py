"""Measure the vertical ink span of manually located parenthesised variables on 118."""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

# (strip start, left, top, right, bottom). Include the two parentheses.
# The cutouts are selected after looking at the readings and the photographs.
GROUPS = {
    "x": [
        (2, 915, 69, 1026, 159),
        (2, 1181, 83, 1263, 160),
        (2, 1456, 75, 1538, 155),
        (2, 983, 277, 1065, 357),
        (2, 1214, 277, 1286, 357),
        (2, 1463, 277, 1543, 357),
    ],
    "y": [
        (8, 313, 58, 420, 148),
        (8, 527, 66, 614, 148),
        (8, 153, 332, 254, 428),
        (8, 354, 350, 423, 428),
        (8, 561, 350, 629, 428),
    ],
    "consequent": [
        (8, 1055, 76, 1150, 177),
        (8, 1234, 76, 1325, 177),
    ],
}


def spread(delta, xy, cutoff):
    _, left, top, right, bottom = xy
    row, _ = np.nonzero(delta[top:bottom, left:right] > cutoff)
    if row.size < 50:
        raise ValueError("too little ink")
    low, high = np.percentile(row, [5, 95], method="nearest")
    return int(high - low)


def run(folder):
    deltas = {}
    for strip in (2, 8):
        with Image.open(folder / f"118-{strip}.png") as im:
            a = np.asarray(im.convert("L"), np.float32)
        deltas[strip] = cv2.GaussianBlur(a, (0, 0), 16) - a
    return {
        cutoff: {
            name: [spread(deltas[box[0]], box, cutoff) for box in boxes]
            for name, boxes in GROUPS.items()
        }
        for cutoff in (18, 24, 30, 36)
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("strips", type=Path)
    print(json.dumps(run(parser.parse_args().strips), indent=2))
