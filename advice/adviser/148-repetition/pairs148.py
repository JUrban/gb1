"""Located sites, pre-existing math boundaries and pixel comparisons for 148."""

import random
import sys
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "146-stability"))
import ink146 as ink

stream = ink.c.stream
r = ink.c.r


class Data(NamedTuple):
    sites: list
    rows: np.ndarray
    photos: np.ndarray
    pages: np.ndarray
    blanks: np.ndarray
    groups: list
    pairs: list
    order: list


def inventory():
    sites, y = r.inventory()
    order = stream.indexed(sites)
    photos = np.empty(len(sites), dtype=int)
    for i, ids in enumerate(order):
        photos[ids] = i
    # Preserve row IDs even across excluded pages.
    points = {}
    for row, (p, line, slots) in enumerate(r.locations.inventory()):
        for n, _, _, xy in line:
            key = (row, p, *xy[:2])
            if key in points:
                raise ValueError("ambiguous point")
            points[key] = (n, slots[n][1])
    rows = np.array([s.row for s in sites])
    pages = np.array([s.page for s in sites])
    blanks = np.empty_like(rows)
    spans = {}
    for i, s in enumerate(sites):
        n, math_id = points[s.row, s.page, s.x, s.y]
        if math_id % 2 != 1:
            raise ValueError("outside math")
        blanks[i] = n
        spans.setdefault((s.page, s.row, math_id), []).append(i)
    groups = [g for g in spans.values() if len(g) > 1]
    pairs = [[] for _ in order]
    for g in groups:
        if len(set(photos[g])) != 1 or not (np.diff(blanks[g]) > 0).all():
            raise ValueError("unordered span or mixed photos")
        pairs[photos[g[0]]].extend(combinations(g, 2))

    # Annotation batches add rows out of page order. Use the manuscript
    # address for ordering, while retaining 143's original gallery indices.
    address = {
        (page, *xy[:2]): (tag, n)
        for page, contents in r.locations.h.prev.sites().items()
        for tag, line, _ in contents
        for n, _, _, xy in line
    }
    line_id = []
    for i, s in enumerate(sites):
        tag, n = address[s.page, s.x, s.y]
        prefix, num = tag.rsplit("_r", 1)
        if int(prefix[1:]) != s.page or n != blanks[i]:
            raise ValueError("inconsistent manuscript address")
        line_id.append(int(num))
    if len(set(zip(pages, line_id, strict=True))) != len(set(rows)):
        raise ValueError("ambiguous manuscript rows")

    def key(pair):
        a, b = pair
        return pages[a], line_id[a], blanks[a], blanks[b]

    pairs = [np.asarray(sorted(ps, key=key)) for ps in pairs]
    if (len(groups), sum(map(len, pairs))) != (55, 521):
        raise ValueError("changed span inventory")
    return Data(sites, rows, photos, pages, blanks, groups, pairs, order), y


class Ink(NamedTuple):
    full: np.ndarray
    direct: np.ndarray
    sim: np.ndarray
    low: np.ndarray
    high: np.ndarray


def compare(data):
    """No letter answers needed here. Use 146 with every site as a potential example."""
    sites = data.sites
    pages = ink.p.placement.masks(sites)
    x = np.array([s.x // 2 for s in sites])
    if any(
        not 4 <= u < pages[s.page].shape[1] - 4 for s, u in zip(sites, x, strict=True)
    ):
        raise ValueError("off-page example")
    base = ink.p.patches(sites, pages, x)
    examples = np.concatenate(
        [ink.p.patches(sites, pages, x + d) for d in range(-4, 5)]
    )
    raw = np.stack(
        [
            ink.scores(base, examples, v).reshape(len(x), 9, len(x)).transpose(0, 2, 1)
            for v in ("full", "centre")
        ]
    )
    pooled = ink.windows(raw, 2, True)
    return Ink(
        raw[0, :, :, 4],
        raw[:, :, :, 4].sum(0),
        pooled[:, :, :, 2].sum(0),
        pooled.min(-1),
        pooled.max(-1),
    )


def galleries(data, table, count=2048):
    dummy = np.full(len(data.sites), "?")
    fixed = stream.pass_once(table.full, dummy, data.order, "recurring")[0]
    rng = random.Random(143)
    return np.array(
        [fixed] + [[rng.choice(ids) for ids in data.order] for _ in range(count)]
    )
