"""Separate replay using both archived locators for missed unary pairs."""

import json
from typing import NamedTuple

import numpy as np

from roles149 import p

loc = p.r.locations.h.prev


class Extra(NamedTuple):
    row: str
    reader: str
    sites: tuple
    names: tuple
    existing: tuple


def placements(data, pairs):
    missing = [x for x in pairs if x.role == "unary" and not x.located()]
    files = {}
    for f in sorted(loc.LOC.glob("*/marks.json")):
        host = json.loads(f.read_text())
        for row in host:
            if row["tag"] in {x.row for x in missing}:
                if row["tag"] in files:
                    raise ValueError("duplicate key")
                files[row["tag"]] = f.parent, host, row
    for x in missing:
        root, host, row = files[x.row]
        page = int(row["page"][1:])
        example = data.sites[np.flatnonzero(data.pages == page)[0]]
        # A site here is only a source. Use the page's camera ID and
        # give the extra site no row in the scored inventory.
        slots = x.first, x.second
        labels = tuple(row["letters"][n - 1] for n in slots)
        for reader in loc.READERS:
            places = loc.ll.read_places(root / f"places_{reader}.tsv", host)
            pts = [loc.location(places[x.row, n], row["marks"]) for n in slots]
            if None in pts or pts[0] == pts[1]:
                raise ValueError("missing or duplicate placement")
            sites = tuple(p.r.Site(example.photo, page, -1, *v[:2]) for v in pts)
            yield Extra(x.row, reader, sites, labels, (x.a, x.b))


def scores(data, extra):
    """Compute just the new columns of the pooled 148 similarity matrix."""
    ink = p.ink
    pages = ink.p.placement.masks(data.sites)
    base = ink.p.patches(data.sites, pages, np.array([s.x // 2 for s in data.sites]))
    sites = [s for e in extra for s in e.sites]
    x = np.array([s.x // 2 for s in sites])
    images = np.concatenate([ink.p.patches(sites, pages, x + i) for i in range(-2, 3)])
    matrix = sum(ink.scores(base, images, view) for view in ("full", "centre"))
    return matrix.reshape(len(base), 5, len(extra), 2).sum(1)


def available(data, q, extra):
    # Check both blank identity and physical location.
    blocked = {i for i in extra.existing if i is not None}
    for s in extra.sites:
        blocked.update(
            i
            for i, z in enumerate(data.sites)
            if (s.page, s.x, s.y) == (z.page, z.x, z.y)
        )
    return ~np.isin(q, list(blocked)).any(1)
