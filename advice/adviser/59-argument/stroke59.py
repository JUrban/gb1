"""Exploratory measurement of the small rightward stroke named by the H29 reader."""

import json

import cv2
import numpy as np
from PIL import Image, ImageOps

from checks59 import CHECKS
from return59 import LOOPS
from search59 import ROOT


def protrusion(mask):
    """Maximum right and left reach at mid height, relative to the end-to-end chord."""
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    if count < 2:
        raise ValueError("empty sign")
    index = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    y, x = np.where(labels == index)
    h = int(y.max() - y.min())
    if h < 5:
        raise ValueError("short sign")
    yy = (y - y.min()) / h
    top = yy <= 0.1
    bottom = yy >= 0.9
    slope = (x[bottom].mean() - x[top].mean()) / (yy[bottom].mean() - yy[top].mean())
    dx = x - x[top].mean() - slope * (yy - yy[top].mean())
    central = dx[(yy >= 0.35) & (yy <= 0.7)]
    return [round(float(np.max(side) / h), 3) for side in (central, -central)]


def report():
    with Image.open(ROOT / "photos/PB-Vorl1927/IMG_1094.jpeg") as im:
        a = np.array(ImageOps.exif_transpose(im).convert("L"), dtype=np.float32)
    contrast = cv2.GaussianBlur(a, (0, 0), 12) - a
    out = {}
    for name in LOOPS:
        _, (x, y, u, v) = CHECKS[name]
        out[name] = {t: protrusion(contrast[y:v, x:u] > t) for t in (35, 50, 65)}
    return out


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
