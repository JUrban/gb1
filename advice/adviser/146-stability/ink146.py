"""Observed similarity over example x offsets, with targets always held fixed."""

import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "145-pointing"))
import point145 as p

c = p.c
RADIUS = 7


class Panel(NamedTuple):
    y: np.ndarray
    questions: np.ndarray
    recipients: np.ndarray
    auto: np.ndarray
    order: list
    full: np.ndarray
    narrow: np.ndarray


def scores(target, examples, view):
    return c.r.optical.similarity(
        c.patch_view(target, view), c.patch_view(examples, view)
    )


def shifted(sites, pages, x, target, view):
    """Rows are targets, columns are sources, final index is displacement."""
    if any(
        not 0 <= u - RADIUS <= u + RADIUS < pages[s.page].shape[1]
        for s, u in zip(sites, x, strict=True)
    ):
        raise ValueError("example could leave page")
    examples = np.concatenate(
        [p.patches(sites, pages, x + d) for d in range(-RADIUS, RADIUS + 1)]
    )
    return (
        scores(target, examples, view)
        .reshape(len(target), -1, len(sites))
        .transpose(0, 2, 1)
    )


def diagrams():
    sites, y, slots = c.diagrams()
    pages = p.placement.masks(sites)
    est = p.automatic(sites, pages)
    base = p.patches(sites, pages, est["offset"])
    tables = {v: {("offset", "offset"): scores(base, base, v)} for v in p.VIEWS}
    qs, ok = p.panel(sites, slots, tables)
    wide = p.patches(sites, pages, est["mass"])
    thin = p.patches(sites, pages, est["box"])
    x = p.placement.marked(slots)
    return Panel(
        y,
        np.asarray(qs),
        ok,
        scores(wide, wide, "full"),
        c.stream.indexed(sites),
        shifted(sites, pages, x, wide, "full"),
        shifted(sites, pages, x, thin, "centre"),
    )


def located():
    sites, y = c.r.inventory()
    pages = p.placement.masks(sites)
    x = np.array([s.x // 2 for s in sites])
    base = p.patches(sites, pages, x)
    sim = scores(base, base, "full")
    order = c.stream.indexed(sites)
    qs, other = [c.stream.pass_once(sim, y, order, k)[0] for k in c.stream.POLICIES]
    ok = c.keep(len(y), [qs, other])
    selected = [sites[i] for i in qs]
    return Panel(
        y,
        np.asarray(qs),
        ok,
        sim,
        order,
        shifted(selected, pages, x[qs], base, "full"),
        shifted(selected, pages, x[qs], base, "centre"),
    )


def windows(x, radius, average):
    """Never truncate the pooling window when the example moves."""
    n = x.shape[-1] // 2
    if radius < 0 or n < radius + 2 or x.shape[-1] != 2 * n + 1:
        raise ValueError("need two extra shifts on both sides")
    if average:
        return np.lib.stride_tricks.sliding_window_view(x, 5, axis=-1)[
            ..., n - radius - 2 : n + radius - 1, :
        ].sum(-1)
    return x[..., n - radius : n + radius + 1]


def methods(panel):
    for name, values in (
        ("wide", panel.full),
        ("narrow", panel.narrow),
        ("both", panel.full + panel.narrow),
    ):
        for average in (False, True):
            yield name + ("-five" if average else "-one"), windows(values, 5, average)


def fixed(panel):
    """Select only the requested examples, even in the all-triples table."""
    q = panel.questions
    if panel.full.shape[1] == len(q):
        return panel
    return panel._replace(full=panel.full[:, q], narrow=panel.narrow[:, q])
