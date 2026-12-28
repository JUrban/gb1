"""Region coordinates are relative to the centre x and top of the 162-row crop."""

from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
SHAPE = (162, 202)


def load():
    regions = {}
    for line in (HERE / "regions.txt").read_text().splitlines():
        num, label, rest = line.split(maxsplit=2)
        k = int(num)
        if k in regions:
            raise ValueError("duplicate region")
        shapes = []
        for region in rest.split("|"):
            canvas = np.zeros(SHAPE, np.uint8)
            if region.strip() != "-":
                coords = np.array(
                    [list(map(int, p.split(","))) for p in region.split()], np.int32
                )
                if (
                    len(coords) < 3
                    or coords.min() < 0
                    or coords[:, 0].max() > 100
                    or coords[:, 1].max() > 161
                ):
                    raise ValueError("invalid region")
                coords[:, 0] += 101
                cv2.fillPoly(canvas, [coords], 1)
            shapes.append(canvas.astype(bool))
        if (
            len(shapes) != len(label)
            or len(shapes) > 2
            or np.sum(shapes, axis=0).max() > 1
        ):
            raise ValueError(f"inconsistent labels or overlapping regions at {k}")
        regions[k] = (label, shapes)
    return regions


def masks(gray, shapes):
    if gray.shape != SHAPE:
        raise ValueError("crop size changed")
    ink = (gray < 0.75 * np.median(gray)).astype(np.uint8)
    edges = cv2.dilate(ink, np.ones((5, 5), np.uint8)).astype(bool)
    return [edges & region for region in shapes]
