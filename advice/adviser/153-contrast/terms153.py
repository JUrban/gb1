"""Locate and compare term bodies. Keys stay separate until evaluation."""

import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "148-repetition"), str(HERE.parent / "150-renamings")]
import find150 as f
import pairs148 as p

ROWS = {55: (14, 15), 57: (19, 21), 102: (6, 7), 103: (12, 13), 109: (20, 21, 23)}
MAIN = (55, 57, 102, 103)
PARTNER = {55: 57, 57: 55}
SHIFTS = (0, -8, 8)


def arity(page):
    return 2 if page in (102, 103) else 3


def sites():
    photos = f.pages()
    groups = defaultdict(list)
    for row in (HERE / "points.tsv").read_text().splitlines():
        address, i, x, y = row.split()
        page, n = map(int, address.split("."))
        group = groups[page, n]
        if int(i) != len(group) + 1:
            raise ValueError("out of order point")
        group.append(p.r.Site(photos[page], page, n, int(x), int(y)))
    if list(groups) != [(page, n) for page, rows in ROWS.items() for n in rows]:
        raise ValueError("changed inventory")
    result = []
    indices = {}
    for (page, n), group in groups.items():
        if len(group) != 2 + 2 * arity(page):
            raise ValueError("missing position")
        indices[page, n] = np.arange(len(result), len(result) + len(group))
        result.extend(group)
    return result, indices


def similarity(points, masks=None):
    ink = p.ink
    if masks is None:
        masks = ink.p.placement.masks(points)
    x = np.array([s.x // 2 for s in points])
    center = ink.p.patches(points, masks, x)
    views = np.concatenate([ink.p.patches(points, masks, x + i) for i in range(-2, 3)])
    sims = sum(ink.scores(center, views, view) for view in ("full", "centre"))
    sims = sims.reshape(len(points), 5, len(points)).mean(1) / 2
    sims /= ink.c.r.optical.reader.SCALE
    return (sims + sims.T) / 2


def matrices():
    points, indices = sites()
    masks = p.ink.p.placement.masks(points)
    results = set()
    for (page, _), ids in indices.items():
        results.update(ids[-arity(page) :])
    for dx in SHIFTS:
        moved = [
            s._replace(x=s.x + dx) if i in results else s for i, s in enumerate(points)
        ]
        yield dx, similarity(moved, masks), indices


def unpack(page, raw):
    """Return (equality, premise, result) using the same order as points.tsv."""
    shape, names = f.mask(raw)
    if page in (55, 57) and shape == "□=□→(Z□(□,□,□)→Z□(□,□,□))":
        if names[2] != names[6]:
            raise ValueError("predicate changed")
        return names[:2], names[3:6], names[7:]
    if page == 102 and shape == r"\&(□)(□)(□)(B(□,□)\&I(□,□)→B(□,□))":
        return names[5:7], names[3:5], names[7:]
    if page == 103 and shape == r"□=□\&□\varepsilon□→□\varepsilon□":
        return names[:2], names[2:4], names[4:]
    if page == 109 and shape.replace("'", "") == r"\Phi(□,□,□)\&□=□→\Phi(□,□,□)":
        marked = [
            letter + prime
            for letter, prime in zip(names, re.findall("□('?)", shape), strict=True)
        ]
        return marked[3:5], marked[:3], marked[5:]
    raise ValueError(f"check shape on {page}")


def change(equality, premise, result):
    places = [i for i, (a, b) in enumerate(zip(premise, result, strict=True)) if a != b]
    if len(places) != 1:
        return None
    i = places[0]
    for flip in (0, 1):
        if premise[i] == equality[flip] and result[i] == equality[1 - flip]:
            return i, flip
    return None


def answers():
    lines = f.rows(ROWS)
    for page, rows in ROWS.items():
        for n in rows:
            layer, line = lines[page, n]
            if layer != "M":
                raise ValueError("reference layer changed")
            raw = line.split("$")[-2]
            terms = unpack(page, raw)
            yield (page, n), terms, change(*terms)
