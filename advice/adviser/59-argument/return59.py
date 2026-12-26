"""Revisit the comparisons cited by H29 with search59's fixed retrieval method."""

import json

import cv2
import numpy as np

from checks59 import CHECKS
from search59 import PAPER, centre, locate, region, search, surface

PAIRS = [("z9", "z8"), ("g9", "g8")]
LOOPS = ("z8", "z9", "z_start", "zu1", "zu2")


def local(query):
    """Maximum in the predetermined square about each comparison sign."""
    out = {}
    template = region(*CHECKS[query])
    for p in (8, 9):
        rect = PAPER[p]
        scores = surface(region(p, rect), template, (0.8, 1, 1.2))
        for t in LOOPS:
            q, x, y = centre(t, CHECKS)
            if q != p or t == query:
                continue
            u = 2 * (np.arange(scores.shape[1]) + rect[0] // 2)
            v = 2 * (np.arange(scores.shape[0]) + rect[1] // 2)
            hit = scores[np.ix_(abs(v - y) <= 22, abs(u - x) <= 22)]
            out[t] = round(float(hit.max()), 4)
    return out


def report():
    cv2.setNumThreads(1)
    ranks = {}
    for x, y in PAIRS:
        for q, t in ((x, y), (y, x)):
            ranks[q + "->" + t] = {}
            for kind in ("native", "fixed", "mirror"):
                hits = search(q, kind == "mirror", kind == "fixed", CHECKS)
                ranks[q + "->" + t][kind] = locate(hits, t, CHECKS)
    return {"ranks": ranks, "loops": {t: local(t) for t in LOOPS}}


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
