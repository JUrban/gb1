"""Exploratory replay. Withhold all active minor-premise names in one figure."""

import sys
from itertools import permutations
from math import fsum

import diagnose155 as d

r = d.r


def symmetric():
    # Reuse the appearance scores only. Drop all nonparticipating rows
    # before assigning the letters. No named upper examples enter the scores.
    sys.path.insert(0, str(r.ink.HERE.parent / "154-links"))
    import links154 as previous

    _, _, points, moving, indices, _ = previous.inventory()
    dx, scores = next(previous.optics(points, moving, indices))
    if dx != 0:
        raise ValueError("unexpected shift")
    return scores


def recognize(major, refs, tiles, ends):
    """No readings of other minor premises. Distinct endings share visual evidence."""
    independent = [
        d.independent(g, refs, e, major[:-1]) for g, e in zip(tiles, ends, strict=True)
    ]
    assignment = min(
        permutations(major[:-1], len(ends)),
        key=lambda seq: (-fsum(e[c] for e, c in zip(ends, seq, strict=True)), seq),
    )
    distinct = [s[:-1] + c for s, c in zip(independent, assignment, strict=True)]
    return independent, distinct


def review(panel, major, result, donors):
    """Use only the proposed panel and named rows outside this figure."""
    seen = set(donors.values())
    for i, s in enumerate(panel):
        valid, _, fixed = r.h.repairs(
            panel[:i] + panel[i + 1 :], major, result, donors.items()
        )
        yield s not in seen, not valid and bool(fixed) and s not in fixed


def replay(images, dx, verbose=False, prior=None):
    panels, key, rects, points, major_points, cases = r.inventory()
    photos = r.h.f.pages()
    groups = r.ink.extract(images, rects, dx)
    refs = r.examples(panels, key, groups)
    counts = [0] * 6
    flags = [[], [], []]
    errors = []
    for b in panels:
        a, p = b.address, b.page
        if a == "33.06":
            continue
        ids = [i for i in b.upper if (a, i) in cases]
        major, result = key[p, b.lower], key[p, b.result]
        templates = {
            c: r.ink.window(images[p], pt)
            for c, pt in zip(major[:-1], major_points[a], strict=True)
        }
        ends = []
        for i in ids:
            q = r.ink.window(images[p], points[p, i])
            ends.append({c: float(q @ v) for c, v in templates.items()})
        if prior is not None:
            ends = [
                dict(zip(major[:-1], prior[a][b.upper.index(i)], strict=True))
                for i in ids
            ]
        independent, distinct = recognize(
            major, refs[a], [groups[p, i] for i in ids], ends
        )
        valid = r.h.check(distinct, major, result)[0]
        donors = dict(r.h.sources(b, key, photos, "both"))
        checks = list(review(distinct, major, result, donors))
        gold = [key[p, i] for i in ids]
        clean = list(review(gold, major, result, donors))
        if verbose:
            print(a, gold, independent, distinct, "valid" if valid else "invalid")
        counts[2] += independent == gold
        counts[3] += distinct == gold
        counts[4] += valid
        counts[5] += sorted(distinct) == sorted(gold)
        for n, i in enumerate(ids):
            counts[0] += independent[n] == gold[n]
            counts[1] += distinct[n] == gold[n]
            if distinct[n] != gold[n]:
                errors.append((p, i))
            for j, flag in enumerate((*checks[n], clean[n][1])):
                if flag:
                    flags[j].append((p, i))
    return tuple(counts), errors, flags


if __name__ == "__main__":
    images = r.ink.photos()
    for dx, scores in ((0, None), (-8, None), (8, None), (0, symmetric())):
        print("ending matcher", "154" if scores is not None else "155")
        counts, errors, flags = replay(images, dx, dx == 0, scores)
        print(
            dx,
            "independent & distinct rows, independent & distinct figures, distinct valid, distinct unordered",
            counts,
        )
        print("errors", errors, "novelty, disagreement, clean controls", flags)
