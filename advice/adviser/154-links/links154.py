"""Test whether candidate conclusions recur on the last premise of a Hertz proof."""

import sys
from itertools import product
from math import fsum

import numpy as np

from layout154 import HERE, blocks, f, manifest, material

sys.path.insert(0, str(HERE.parent / "153-contrast"))
import terms153 as t


def inventory():
    layout, occupied, key = material()
    if manifest(layout, occupied) != (HERE / "masked.tsv").read_text():
        raise ValueError("changed layout")
    panels = list(blocks(layout, occupied))
    photos = f.pages()
    points, indices, moving, layers = [], {}, set(), {}
    lines = iter((HERE / "points.tsv").read_text().splitlines())
    for b in panels:
        (layer,) = {layout[b.page, n].layer for n in (*b.upper, b.lower, b.result)}
        layers[b.address] = layer
        rows = b.upper + (b.lower,) * layout[b.page, b.lower].width
        start = len(points)
        split = start + len(b.upper)
        indices[b.address] = (slice(start, split), slice(split, start + len(rows)))
        moving.update(range(start, split))
        for i, n in enumerate(rows, 1):
            addr, ordinal, x, y = next(lines).split()
            if addr != b.address or int(ordinal) != i:
                raise ValueError("changed point order")
            points.append(t.p.r.Site(photos[b.page], b.page, n, int(x), int(y)))
    if next(lines, None) is not None or len(points) != 74 or len(moving) != 35:
        raise ValueError("changed point count")
    return panels, layers, points, moving, indices, key


def optics(points, moving, indices):
    masks = t.p.ink.p.placement.masks(points)
    for dx in t.SHIFTS:
        moved = [
            s._replace(x=s.x + dx) if i in moving else s for i, s in enumerate(points)
        ]
        scores = t.similarity(moved, masks)
        yield dx, {a: scores[ix] for a, ix in indices.items()}


def assignments(m, n):
    """-1 skips a supplier. Each lower position may be used at most once."""
    for guess in product(range(-1, n), repeat=m):
        used = [j for j in guess if j >= 0]
        if used and len(used) == len(set(used)):
            yield guess


def implied(upper, left, guess):
    terms = set(left)
    terms.difference_update(left[j] for j in guess if j >= 0)
    for s, j in zip(upper, guess, strict=True):
        if j >= 0:
            terms.update(s)
    return terms


def order(g):
    active = tuple(j >= 0 for j in g)
    return sum(active), active[::-1], tuple(-j for j in g)


def choose(upper, lower, result, ink):
    """Only the left sides of the suppliers are provided."""
    left, goal = lower[:-1], result[:-1]
    m, n = len(upper), len(left)
    if ink.shape != (m, n) or not np.isfinite(ink).all():
        raise ValueError("invalid comparisons")
    pool = list(assignments(m, n))
    width = [g for g in pool if len(implied(upper, left, g)) == len(goal)]
    full = []
    if len(set(left)) == n and lower[-1] == result[-1] and len(set(goal)) == len(goal):
        full = [g for g in width if implied(upper, left, g) == set(goal)]

    def score(g):
        return fsum(ink[i, j] for i, j in enumerate(g) if j >= 0)

    def best(options, criterion):
        return max(options, key=lambda g: (criterion(g), order(g)), default=(-1,) * m)

    # A unanimous skip and an undecided position both make no link.
    forced = [set(col) for col in zip(*full)] if full else [set() for _ in upper]
    decisions = {
        "first": (0,) * m,
        "local": tuple(map(int, ink.argmax(axis=1))),
        "injective": best(pool, lambda g: (order(g)[0], score(g))),
        "width": best(width, score),
        "order": best(full, order),
        "sum": best(full, score),
        "mean": best(full, lambda g: score(g) / order(g)[0]),
        "forced": tuple(next(iter(js)) if len(js) == 1 else -1 for js in forced),
    }
    # Exploratory control. Keep the latest suppliers up to the capacity of L.
    max_order = max(order(g)[:2] for g in pool)
    recent = [g for g in pool if order(g)[:2] == max_order]
    decisions["recent"] = best(recent, score)
    return decisions, full, forced


def truth(ends, left):
    return tuple(tuple(j for j, c in enumerate(left) if c == e) for e in ends)


def compare(guess, answers):
    """C correct, W wrong slot, F false link, M missed, S correct silence."""
    return "".join(
        ("M" if positions else "S")
        if j < 0
        else "C"
        if j in positions
        else "W"
        if positions
        else "F"
        for j, positions in zip(guess, answers, strict=True)
    )


def exact(codes):
    return not set(codes) - set("CS")


def show(g):
    return "".join("-" if j < 0 else str(j + 1) for j in g)


def evaluate(panels, layers, key, scores, dx):
    stats = {}
    if dx == 0:
        print(
            "panel layer possible exact_in_pool forced_skip targets first local injective width order sum mean forced recent"
        )
    for b in panels:
        a = b.address
        suppliers = [key[b.page, r] for r in b.upper]
        lower, result = key[b.page, b.lower], key[b.page, b.result]
        choices, pool, forced = choose(
            [s[:-1] for s in suppliers], lower, result, scores[a]
        )
        answers = truth([s[-1] for s in suppliers], lower[:-1])
        included = sum(exact(compare(g, answers)) for g in pool)
        skip = sum(js == {-1} for js in forced)
        if dx == 0:
            target = "".join(
                str(js[0] + 1) if len(js) == 1 else "-" if not js else str(js)
                for js in answers
            )
            print(
                a,
                layers[a],
                len(pool),
                included,
                skip,
                target,
                *map(show, choices.values()),
            )
        for name, g in choices.items():
            code = compare(g, answers)
            for layer in (layers[a], "all"):
                stats.setdefault((layer, name), []).append(code)
    print("dx layer rule correct wrong false missed silence abstained exact panels")
    for (layer, name), rows in sorted(stats.items()):
        if dx and layer != "all":
            continue
        codes = "".join(rows)
        print(
            dx,
            layer,
            name,
            *(codes.count(c) for c in "CWFMS"),
            codes.count("M") + codes.count("S"),
            sum(map(exact, rows)),
            len(rows),
        )


if __name__ == "__main__":
    panels, layers, points, moving, indices, key = inventory()
    for dx, scores in optics(points, moving, indices):
        evaluate(panels, layers, key, scores, dx)
