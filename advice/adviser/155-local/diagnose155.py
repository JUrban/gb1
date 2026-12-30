"""After seeing scores. Separate order effects from checks for stray ink."""

from collections import defaultdict
from itertools import permutations

import read155 as r

# Indices in the observed components, from looking back at the failed cases.
IGNORE = {(31, 25): {0, 4}, (32, 11): {3}, (34, 1): {2}}


def clean(groups, rect):
    height = rect[3] - rect[1]
    return [g for g in groups if g[1].min() > 0 and g[1].max() < height - 1]


def independent(groups, refs, ending, raw):
    def nearest(scores):
        return min(scores, key=lambda c: (-scores[c], c))

    end = nearest({s[-1]: ending[s[-1]] for s in raw})
    return (
        "".join(
            nearest({c: float(q @ v) for c, v in refs.items()})
            for q in map(r.ink.shape, groups)
        )
        + end
    )


def diagnostics(images):
    panels, key, rects, points, major_points, cases = r.inventory()
    groups = r.ink.extract(images, rects, 0)
    refs = r.examples(panels, key, groups)
    by_address = {b.address: b for b in panels}
    for (a, n), (target, category) in cases.items():
        if category == "gap":
            continue
        b = by_address[a]
        loc = b.page, n
        major, result = key[b.page, b.lower], key[b.page, b.result]
        others = [key[b.page, j] for j in b.upper if j != n]
        raw, legal = r.candidates(others, major, result)
        query = r.ink.window(images[b.page], points[loc])
        ending = {
            c: float(query @ r.ink.window(images[b.page], p))
            for c, p in zip(major[:-1], major_points[a], strict=True)
        }
        tiles = groups[loc]
        pool = r.length_pool(legal, len(tiles))
        permuted = [
            "".join(perm) + s[-1] for s in pool for perm in permutations(s[:-1])
        ]

        def read(chunks, options=legal, ref=refs[a], scores=ending):
            return r.best(r.length_pool(options, len(chunks)), chunks, ref, scores)

        yield (
            loc,
            target,
            {
                "independent": independent(tiles, refs[a], ending, raw),
                "permutations": read(tiles, permuted),
                "ordered": read(tiles),
                "border": read(clean(tiles, rects[loc])),
                "reviewed": read(
                    [t for i, t in enumerate(tiles) if i not in IGNORE.get(loc, set())]
                ),
            },
        )


def alarms(rows, scope):
    options = {(a, n): fixed for a, n, _, _, (_, _, fixed) in r.h.tasks(scope)}
    for a, n, category, target, _, _, _, choices, _ in rows:
        if category == "gap":
            continue
        fixed = options[a, n]
        guess = choices["full"]
        alarm = bool(fixed) and guess not in fixed
        yield (int(a[:2]), n), category != "passes", guess != target, alarm


def run(images):
    scores = defaultdict(int)
    for loc, target, variants in diagnostics(images):
        for name, guess in variants.items():
            scores[name] += target == guess
        if any(guess != target for guess in variants.values()):
            print(loc, target, variants)
    print("exact out of 30", dict(scores))
    for dx in (0, -8, 8):
        rows = list(r.trials(images, dx))
        for scope in ("past", "both", "other_photo"):
            data = list(alarms(rows, scope))
            for subgroup in (True, False):
                subset = [
                    (loc, wrong, flag)
                    for loc, broken, wrong, flag in data
                    if broken == subgroup
                ]
                print(
                    dx,
                    scope,
                    "broken" if subgroup else "passes",
                    "caught",
                    [loc for loc, w, f in subset if w and f],
                    "missed",
                    [loc for loc, w, f in subset if w and not f],
                    "false",
                    [loc for loc, w, f in subset if not w and f],
                )


if __name__ == "__main__":
    run(r.ink.photos())
