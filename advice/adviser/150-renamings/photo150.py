"""Hold out the source photo completely from the 148 target inventory."""

import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import find150 as f

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "149-binders"))
import rename149 as ren

p, s, t = ren.p, ren.s, ren.t
SHIFTS = ((0, 0), (-8, 0), (8, 0), (0, -8), (0, 8))


def examples(data):
    photo = f.pages()[82]
    if photo in {a.photo for a in data.sites}:
        raise ValueError("target shares source photograph")
    raw = [
        list(map(int, l.split()))
        for l in (HERE / "points.tsv").read_text().splitlines()
    ]
    if [v[0] for v in raw] != [20, 21, 22]:
        raise ValueError("unexpected rows")
    for dx, dy in SHIFTS:
        for row, x, y, u, v in raw:
            sites = tuple(
                p.r.Site(photo, 82, row, j + dx, k + dy) for j, k in [(x, y), (u, v)]
            )
            yield SimpleNamespace(sites=sites)


def columns(data):
    """Page 82 is on a new photograph. Include it only as an example."""
    ink = p.ink
    sites = [site for pair in examples(data) for site in pair.sites]
    pages = ink.p.placement.masks([*data.sites, *sites])
    base = ink.p.patches(data.sites, pages, np.array([v.x // 2 for v in data.sites]))
    x = np.array([v.x // 2 for v in sites])
    images = np.concatenate([ink.p.patches(sites, pages, x + i) for i in range(-2, 3)])
    scores = sum(ink.scores(base, images, v) for v in ("full", "centre"))
    return scores.reshape(len(data.sites), 5, len(SHIFTS), 6).sum(1)


def source_names():
    forms, _, _, key = f.prepare(f.rows([82]))
    names = []
    for row in (20, 21, 22):
        (expr,) = [a for a in forms if a.address == f.Address(82, row, 1)]
        ((_, j),) = expr.pairs
        names.extend(key[expr.address][j : j + 2])
    return "".join(names)


def policies(state, cols, names):
    # The only jointly requested within-formula names are the row 20 baseline.
    copied = "".join(c * 2 for c in names[::2])
    return {
        "same20": ren.joint(state, cols, names, (0, 1)),
        "declarations": ren.joint(state, cols, names, (0, 4)),
        "propagate": ren.joint(state, cols, copied, (0, 1, 4, 5)),
        "repeat20-21": ren.joint(state, cols, copied, (0, 1, 2, 3)),
        "constant": ren.joint(state, cols, "xxxxxx", (0, 1, 4, 5)),
    }


def summarize(data, y, state, preds, check, drop):
    keep = state.untouched & ~np.isin(data.photos, drop)
    scores = s.score(
        data, y, state, keep, {k: (v, None) for k, v in preds.items()}, check
    )
    for k, z in scores.items():
        gap = z[1:, 2] - scores["same20"][1:, 2]
        print(
            k,
            "fixed",
            *z[0, :4],
            "random",
            *z[1:, :4].mean(0).round(4),
            "wtl",
            sum(gap > 0),
            sum(gap == 0),
            sum(gap < 0),
        )
    print("base correct/n", *z[0, 5:7], *z[1:, 5:7].mean(0).round(4))

    comparison = (scores["propagate"] - scores["repeat20-21"])[1:, 2]
    print(
        "propagate vs four x wtl",
        sum(comparison > 0),
        sum(comparison == 0),
        sum(comparison < 0),
    )


def breakdown(data, y, state, preds, check):
    print("page contributions in order", *preds)
    prior = state.prediction == y
    changes = [(pred == y).astype(int) - prior for pred in preds.values()]
    for ids in data.order:
        net = np.array(
            [(change[:, ids] * state.untouched[:, ids]).sum(1) for change in changes]
        )
        print(
            sorted(set(data.pages[ids].tolist())),
            "fixed",
            *net[:, 0],
            "random",
            *net[:, 1:].mean(1).round(3),
        )
    print(
        "123.10/4 fixed key, old, new",
        y[check],
        state.prediction[0, check],
        *[v[0, check] for v in preds.values()],
    )
    eligible = state.untouched[1:, check]
    print("123.10/4 random n", sum(eligible))
    for name, change in zip(preds, changes, strict=True):
        scores = change[1:, check][eligible]
        print(name, "fix harm", sum(scores > 0), sum(scores < 0))


def report(data, y, table, matrix):
    names = source_names()
    print("source names", names)
    check = ren.r.addresses(data)["p123_r10", 4]
    q = p.galleries(data, table)
    state = t.read(table, data, q, y[q])
    for shift, cols in zip(SHIFTS, matrix.transpose(1, 0, 2), strict=True):
        preds = policies(state, cols, names)
        for drop in ([], [data.photos[check]]):
            print("offset", shift, "excluded", drop, "fix harm net spans")
            summarize(data, y, state, preds, check, drop)
        if shift == (0, 0):
            breakdown(data, y, state, preds, check)


if __name__ == "__main__":
    data, y = p.inventory()
    report(data, y, p.compare(data), columns(data))
