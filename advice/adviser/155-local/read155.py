"""Read a known missing minor without using a gallery of intact premises."""

from collections import defaultdict
from itertools import combinations
from math import fsum

import numpy as np

import ink155 as ink

import look154 as h  # isort: skip

RULES = ("short", "count", "no_check", "full", "reverse", "length_given", "other")


def inventory():
    layout, occupied, key = h.material()
    panels = list(h.blocks(layout, occupied))
    rects, points, major = ink.locations(panels, layout)
    cases = {}
    for block, row, group, target, (valid, _, fixed) in h.tasks("both"):
        if group == "decoy":
            continue
        if group == "natural":
            category = "gap"
        elif valid:
            category = "passes"
        else:
            category = (
                "absent" if not fixed else "single" if len(fixed) == 1 else "many"
            )
        cases[block, row] = (target, category)
    if set(rects) != (
        {(b.page, b.result) for b in panels} | {(int(a[:2]), n) for a, n in cases}
    ):
        raise ValueError("missing or extra rectangles")
    return panels, key, rects, points, major, cases


def candidates(others, major, result):
    """Only the upper row under consideration is missing."""
    strings = (
        "".join(combo) + end
        for k in range(1, len(result))
        for combo in combinations(result[:-1], k)
        for end in major[:-1]
    )
    _, available, legal = h.repairs(others, major, result, enumerate(strings))
    return sorted(available), sorted(legal)


def examples(panels, key, groups):
    refs = {}
    for b in panels:
        where = b.page, b.result
        letters = key[where][:-1]
        tiles = ink.divide(groups[where], len(letters))
        if len(letters) != len(set(letters)) or len(tiles) != len(letters):
            refs[b.address] = {}
        else:
            refs[b.address] = {
                c: ink.shape(tile) for c, tile in zip(letters, tiles, strict=True)
            }
    return refs


def external(b, panels, refs, photos):
    """Exclude the full photograph, including facing pages."""
    pool = defaultdict(list)
    for other in panels:
        if photos[other.page] != photos[b.page]:
            for c, image in refs[other.address].items():
                pool[c].append(image)
    want = refs[b.address].keys()
    if not want <= pool.keys():
        return None
    return {c: np.mean(pool[c], axis=0) for c in want}


def length_pool(strings, count):
    if not count or not strings:
        return []
    k = min((len(s) - 1 for s in strings), key=lambda n: (abs(n - count), n))
    return [s for s in strings if len(s) == k + 1]


def best(pool, groups, refs, ending):
    if not pool or not refs or not ending:
        return None
    letters = ink.divide(groups, len(pool[0]) - 1)
    if not letters:
        return None
    scores = [
        {c: float(query @ v) for c, v in refs.items()}
        for query in map(ink.shape, letters)
    ]

    def score(s):
        return fsum([ending[s[-1]], *(scores[i][c] for i, c in enumerate(s[:-1]))])

    return min(pool, key=lambda s: (-score(s), s))


def predict(others, major, result, groups, refs, ending, other):
    raw, legal = candidates(others, major, result)
    count = len(groups)
    pool = length_pool(legal, count)
    reverse = dict(zip(refs, reversed(refs.values()), strict=True))
    choices = {
        "short": min(legal, key=lambda s: (len(s), s), default=None),
        "count": min(pool, default=None),
        "no_check": best(length_pool(raw, count), groups, refs, ending),
        "full": best(pool, groups, refs, ending),
        "reverse": best(pool, groups, reverse, ending),
        "other": best(pool, groups, other, ending),
    }
    return choices, legal, len(pool)


def trials(images, dx):
    panels, key, rects, points, major_points, cases = inventory()
    photos = h.f.pages()
    groups = ink.extract(images, rects, dx)
    refs = examples(panels, key, groups)
    lookup = {b.address: b for b in panels}
    for (a, n), (target, category) in cases.items():
        b = lookup[a]
        loc = b.page, n
        major, result = key[b.page, b.lower], key[b.page, b.result]
        others = [key[b.page, j] for j in b.upper if j != n]
        query = ink.window(images[b.page], points[loc])
        templates = [ink.window(images[b.page], p) for p in major_points[a]]
        ending = {}
        if query is not None and all(t is not None for t in templates):
            ending = {
                c: float(query @ v) for c, v in zip(major[:-1], templates, strict=True)
            }
        other = external(b, panels, refs, photos)
        choices, legal, size = predict(
            others, major, result, groups[loc], refs[a], ending, other
        )
        # Only the following diagnostic sees the withheld length.
        choices["length_given"] = best(
            [s for s in legal if len(s) == len(target)], groups[loc], refs[a], ending
        )
        if target not in legal:
            raise ValueError("ordered subsequence assumption no longer holds")
        yield (
            a,
            n,
            category,
            target,
            len(groups[loc]),
            len(legal),
            size,
            choices,
            other is not None,
        )


def summary(rows):
    groups = defaultdict(list)
    for a, n, category, target, count, total, size, choices, covered in rows:
        groups[category].append((choices, target))
        if category != "gap":
            groups["all"].append((choices, target))
            groups["expert" if int(a[:2]) <= 32 else "machine"].append(
                (choices, target)
            )
            if count == len(target) - 1:
                groups["correct_count"].append((choices, target))
            if category != "passes":
                groups["broken"].append((choices, target))
            if covered:
                groups["cross"].append((choices, target))
    return {
        g: (len(pairs), *(sum(c[name] == s for c, s in pairs) for name in RULES))
        for g, pairs in groups.items()
    }


if __name__ == "__main__":
    images = ink.photos()
    for dx in (0, -8, 8):
        rows = list(trials(images, dx))
        if dx == 0:
            print("panel row group key components legal at_length", *RULES)
            for a, n, cat, target, count, total, size, choices, _ in rows:
                print(
                    a,
                    n,
                    cat,
                    target,
                    count,
                    total,
                    size,
                    *(choices[r] or "-" for r in RULES),
                )
        print("dx group N", *RULES)
        for label, data in summary(rows).items():
            print(dx, label, *data)
