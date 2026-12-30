"""Change x coordinates only, re-extracting both examples and targets."""

import cv2
import numpy as np

import centre144 as c
from score144 import delta, stats


def marked(slots):
    points = []
    for line in (c.HERE / "clicks.txt").read_text().splitlines():
        key, *xs = line.split()
        points.extend(((key, j), int(x) // 2) for j, x in enumerate(xs))
    if [k for k, _ in points] != slots:
        raise ValueError("unmatched diagram locations")
    return np.array([x for _, x in points])


def masks(sites):
    """The binary half-scale masks from 143, reused at every displacement."""
    cv2.setNumThreads(1)
    ink = c.r.optical.reader.ink132
    out = {}
    for page in sorted({s.page for s in sites}):
        m = ink.ink_mask(ink.darkness(c.r.locations.h.prev.camera(page)))
        h, w = (n // 2 for n in m.shape)
        out[page] = m[: 2 * h, : 2 * w].reshape(h, 2, w, 2).max((1, 3)) > 0
    return out


def adjust(mask, x, y):
    h, w = mask.shape
    l, r = max(0, x - 22), min(w, x + 23)
    col = mask[max(0, y - 15) : min(h, y + 16), l:r].sum(axis=0)
    return int(np.rint(col @ np.arange(l, r) / col.sum())) if col.any() else x


def variants(sites, pages, slots):
    x = np.array([s.x // 2 for s in sites])
    xs = {
        "original": x,
        "mass": np.array(
            [adjust(pages[s.page], u, s.y // 2) for s, u in zip(sites, x, strict=True)]
        ),
    }
    if slots is None:
        step = np.where(np.arange(len(x)) % 2, 10, -10)
        xs.update(left_first=x + step, right_first=x - step)
    else:
        xs["marked"] = marked(slots)
    return xs


def matrices(sites, pages, xs):
    patches = np.stack(
        [
            c.r.optical.patch(pages[s.page], u, s.y // 2)
            for s, u in zip(sites, xs, strict=True)
        ]
    )
    out = {}
    for name in ("full", "centre"):
        v = c.patch_view(patches, name)
        print(name, "empty", int((~v.any((1, 2))).sum()))
        out[name] = c.r.optical.similarity(v, v)
    return out


def compare(sites, y, slots):
    pages = masks(sites)
    locations = variants(sites, pages, slots)
    groups = {"all": np.ones(len(sites), bool)}
    if slots is not None:
        for mode in ("original", "mass"):
            err = abs(locations[mode] - locations["marked"])
            print(
                mode,
                "mean |dx|",
                round(err.mean(), 3),
                "within 10",
                int((err <= 10).sum()),
            )
        moved = abs(locations["original"] - locations["marked"]) > 10
        groups.update(small=~moved, large=moved)
    for mode, x in locations.items():
        print("N", len(y), mode)
        sims = matrices(sites, pages, x)
        if mode == "original":
            rules = c.policies(sims, sites)
            qs = rules["full", False][0]
            ok = c.keep(len(y), [q for q, _ in rules.values()])
            base = {n: y[c.gallery(m, sites)] for n, m in sims.items()}
        pred = {n: y[c.gallery(m, sites)] for n, m in sims.items()}
        for key, include in groups.items():
            print(
                key,
                int(include.sum()),
                "full,centre; paired fixes,harms vs original per method",
            )
            for name, z in pred.items():
                print(
                    name,
                    int(((z == y) & include).sum()),
                    delta(base[name], z, y, include),
                )
            print("switch to narrow", delta(pred["full"], pred["centre"], y, include))
        order = c.stream.indexed(sites)
        print(
            "by photo",
            [
                (
                    int((pred["full"][ix] == y[ix]).sum()),
                    int((pred["centre"][ix] == y[ix]).sum()),
                )
                for ix in order
            ],
        )
        if slots is not None:
            for name, m in sims.items():
                print(
                    "fixed",
                    name,
                    int(ok.sum()),
                    stats(y, ok, *c.predict(m, order, y, qs)),
                )


if __name__ == "__main__":
    compare(*c.diagrams())
    compare(*c.r.inventory(), None)
