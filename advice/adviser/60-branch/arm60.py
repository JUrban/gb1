"""Post hoc. Does the short rightward end actually leave a fork above a loop?"""

import json
import math
from collections import Counter

import cv2
import numpy as np

from sheet60 import both, main_sign, sources

MOVES = ((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1))


def thin(mask):
    """Zhang and Suen's two parallel passes. Pad to preserve ends on a crop edge."""
    a = np.pad(mask.astype(bool), 1)
    while True:
        prev = a.copy()
        for stage in (0, 1):
            z = a[1:-1, 1:-1]
            h, w = z.shape
            around = [a[1 + y : 1 + y + h, 1 + x : 1 + x + w] for y, x in MOVES]
            n, e, s, w = around[::2]
            count = sum(around)
            starts = sum(~around[i - 1] & v for i, v in enumerate(around))
            if stage:
                blocked = (n & e & w) | (n & s & w)
            else:
                blocked = (n & e & s) | (e & s & w)
            z[(count >= 2) & (count <= 6) & (starts == 1) & ~blocked] = False
        if np.array_equal(prev, a):
            return a[1:-1, 1:-1]


def lower_hole(mask):
    """Enclosed four-connected white region with centroid below the midline."""
    _, labels, _, centres = cv2.connectedComponentsWithStats(
        np.pad((~mask).astype("uint8"), 1, constant_values=1), connectivity=4
    )
    return any(
        i != labels[0, 0] and y > (mask.shape[0] + 1) / 2
        for i, (_, y) in enumerate(centres)
        if i
    )


def tips(skeleton):
    ink = set(map(tuple, np.argwhere(skeleton).tolist()))
    graph = {}
    for y, x in ink:
        graph[y, x] = [
            (y + i, x + j)
            for i, j in MOVES
            if (y + i, x + j) in ink
            and not (i and j and ((y + i, x) in ink or (y, x + j) in ink))
        ]
    for end, links in graph.items():
        if len(links) != 1:
            continue
        last, here = end, links[0]
        while len(graph[here]) == 2:
            a, b = graph[here]
            last, here = here, b if a == last else a
        if len(graph[here]) >= 3:
            yield end, here


def calls(mask):
    if mask is None:
        return set()
    hole = lower_hole(mask)
    out = {"loop"} if hole else set()
    h = mask.shape[0] - 1
    for (y, x), (v, u) in tips(thin(mask)):
        dx = (x - u) / h
        dy = (y - v) / h
        if not 1 / 3 <= y / h <= 5 / 6 or abs(dx) < 0.08:
            continue
        short = abs(dx) <= 0.40
        level = math.sqrt(3) * abs(dy) <= abs(dx)
        if dx < 0:
            if hole and short and level:
                out.add("left")
            continue
        if hole:
            out.add("right")
        if short and level:
            out.add("omit_loop")
        if hole and level:
            out.add("omit_length_cap")
        if hole and short:
            out.add("omit_angle")
        if hole and short and level:
            out.add("all")
    return out


def table(items):
    out = {}
    for word, ink in items:
        d = out.setdefault(
            word,
            Counter(
                n=0,
                missing=0,
                loop=0,
                right=0,
                all=0,
                left=0,
                omit_loop=0,
                omit_length_cap=0,
                omit_angle=0,
            ),
        )
        part = main_sign(ink, 50)
        d["n"] += 1
        d["missing"] += int(part is None)
        d.update(calls(None if part is None else part[0]))
    return out


def report():
    cv2.setNumThreads(1)
    _, masks = both()
    return {
        "1927": table(sources()),
        "1929": table((word, ink) for _, word, ink in masks),
    }


if __name__ == "__main__":
    print(json.dumps(report(), ensure_ascii=False, sort_keys=True, indent=2))
