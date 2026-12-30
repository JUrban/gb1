"""Locate Bernays letters in the ink and compare several x estimates separately."""

import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "144-centre"))
import centre144 as c
import place144 as placement

MODES = ("offset", "mass", "box", "mark")
VIEWS = ("full", "centre")
REQUESTS = [("47.16a", 1), ("49.16a", 0), ("51.11b", 0)]


def body(mask, x, y):
    """Return the winning component's horizontal midpoint, or None."""
    h, w = mask.shape
    left, top = max(0, x - 45), max(0, y - 25)
    crop = mask[top : min(h, y + 26), left : min(w, x + 46)]
    stats = cv2.connectedComponentsWithStats(
        np.ascontiguousarray(crop, dtype=np.uint8), connectivity=8
    )[2][1:]
    choices = []
    for a, b, width, height, area in stats.tolist():
        if not (8 <= width <= 50 and 10 <= height <= 40 and area >= 30):
            continue
        if (
            a == 0
            or b == 0
            or a + width == crop.shape[1]
            or b + height == crop.shape[0]
        ):
            continue
        u = left + a + (width - 1) / 2
        v = top + b + (height - 1) / 2
        cost = ((u - x) / 15) ** 2 + ((v - y) / 10) ** 2 - np.log(area)
        choices.append((cost, u))
    return int(np.rint(min(choices)[1])) if choices else None


def automatic(sites, pages):
    offset = np.array([s.x // 2 for s in sites])
    mean, box = [], []
    for s in sites:
        mask, x, y = pages[s.page], s.x // 2, s.y // 2
        mean.append(placement.adjust(mask, x, y))
        box.append(body(mask, x, y))
    use = np.array([b is not None for b in box])
    print("boxes", int(use.sum()), "fallbacks", int((~use).sum()))
    return {
        "offset": offset,
        "mass": np.array(mean),
        "box": np.where(use, box, mean).astype(int),
    }


def patches(sites, pages, x):
    return np.stack(
        [
            c.r.optical.patch(pages[s.page], int(u), s.y // 2)
            for s, u in zip(sites, x, strict=True)
        ]
    )


def prepare(sites, slots):
    pages = placement.masks(sites)
    positions = automatic(sites, pages)
    positions["mark"] = placement.marked(slots)
    for name, arr in positions.items():
        dx = abs(arr - positions["mark"])
        print(
            name,
            "mean |dx|",
            round(float(dx.mean()), 4),
            "within 10",
            int((dx <= 10).sum()),
        )
    images = np.concatenate([patches(sites, pages, positions[k]) for k in MODES])
    sims = {}
    n = len(sites)
    for view in VIEWS:
        v = c.patch_view(images, view)
        print(view, "empty", int((~v.any((1, 2))).sum()))
        table = c.r.optical.similarity(v, v)
        blocks = table.reshape(len(MODES), n, len(MODES), n)
        sims[view] = {
            (t, e): blocks[i, :, j, :]
            for i, t in enumerate(MODES)
            for j, e in enumerate(MODES)
        }
    return sims


def panel(sites, slots, sims):
    original = {v: sims[v]["offset", "offset"] for v in VIEWS}
    rules = c.policies(original, sites)
    q = rules["full", False][0]
    keep = c.keep(len(sites), [qs for qs, _ in rules.values()])
    if [slots[i] for i in q] != REQUESTS or int(keep.sum()) != 147:
        raise ValueError("144 panel changed")
    return q, keep


def choose(sim, queries, replies):
    """Return source indices for all targets, skipping requests with no answer."""
    if len(queries) != len(replies):
        raise ValueError("expected one response field per request")
    usable = np.asarray(queries)[np.asarray(replies) != ""]
    if not len(usable):
        return np.full(sim.shape[0], -1, dtype=int)
    return usable[sim[:, usable].argmax(1)]


def read(sim, queries, replies):
    winner = choose(sim, queries, replies)
    names = dict(zip(queries, replies, strict=True))
    return np.array([names.get(j, "") for j in winner])


def fixed(sites, y, slots, sims):
    qs, keep = panel(sites, slots, sims)
    rows = np.array([s.row for s in sites])
    other = keep & ~np.isin(rows, rows[qs])
    print(
        "queries",
        qs,
        y[qs].tolist(),
        "all",
        int(keep.sum()),
        "other rows",
        int(other.sum()),
    )
    answers = {r: c.archived_labels(slots, r)[qs] for r in ("c", "f")}
    for reader, replies in answers.items():
        print(reader, replies.tolist())
    for view, matrices in sims.items():
        old = read(matrices["offset", "offset"], qs, y[qs]) == y
        print(
            view,
            "target example ncorrect fixes harms away fixes harms archived-c archived-f",
        )
        for (t, e), sim in matrices.items():
            right = read(sim, qs, y[qs]) == y
            vals = [
                int((mask & out).sum())
                for mask in (keep, other)
                for out in (right, ~old & right, old & ~right)
            ]
            real = [
                int(((read(sim, qs, v) == y) & keep).sum()) for v in answers.values()
            ]
            print(t, e, *vals, *real)
        for m in MODES:
            z = y[c.gallery(matrices[m, m], sites)] == y
            print(
                "gallery",
                view,
                m,
                int(z.sum()),
                [int(z[idx].sum()) for idx in c.stream.indexed(sites)],
            )
        for key in (
            ("offset", "offset"),
            ("offset", "mark"),
            ("box", "box"),
            ("box", "mark"),
        ):
            source = choose(matrices[key], qs, y[qs])
            print(
                "other rows correct/wrong by example",
                view,
                *key,
                [
                    (
                        int((other & (source == q) & (y == y[q])).sum()),
                        int((other & (source == q) & (y != y[q])).sum()),
                    )
                    for q in qs
                ],
            )


if __name__ == "__main__":
    sites, y, slots = c.diagrams()
    fixed(sites, y, slots, prepare(sites, slots))
