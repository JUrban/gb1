"""What three exact digit replies buy in the observed table."""

from collections import Counter
from itertools import combinations, product
from statistics import mean

import digits157 as d

t = d.t


def distinguish(solutions, size, distance=1):
    """Do the requested digits separate every pair, even after some answers are lost?"""
    differences = {
        sum(1 << i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y)
        for a, b in combinations(solutions, 2)
    }
    for subset in combinations(range(len(t.NUMS)), size):
        mask = sum(1 << i for i in subset)
        if all((mask & diff).bit_count() >= distance for diff in differences):
            yield subset


def ascending(ds):
    return all(
        tuple(sorted(row[:-1])) == row[:-1]
        for row in (t.instantiate(r, ds) for r in t.RULES)
    )


def trials(vec, solutions):
    similarity = vec @ vec.T
    by_class = [[i for i, v in t.AGREED.items() if v == a] for a in t.DIGITS]
    for sites in product(*by_class):
        answers = dict(zip(sites, t.DIGITS, strict=True))
        rest = [s for s in solutions if all(s[i] == a for i, a in answers.items())]
        fits = {
            i: {a: similarity[i, j] for j, a in answers.items()}
            for i in range(len(t.NUMS))
            if i not in answers
        }
        counts, seqs, n = d.votes(fits, rest)
        targets = set(t.AGREED) - set(sites)

        def exact(ds, targets=targets):
            return sum(ds[i] == t.AGREED[i] for i in targets)

        forced = sum(len({ds[i] for ds in rest}) == 1 for i in targets)
        fixes = harms = 0
        for i, x, y in zip(fits, seqs[1], seqs[2], strict=True):
            if i in targets:
                fixes += x != t.AGREED[i] and y == t.AGREED[i]
                harms += x == t.AGREED[i] and y != t.AGREED[i]
        yield {
            "visual": counts[0],
            "proper": counts[1],
            "joint": counts[2],
            "forced": forced,
            "uniform": mean(map(exact, rest)),
            "fixes": fixes,
            "harms": harms,
            "ties": n > 1,
            "open": len(rest),
            "all": counts[2] == len(targets),
        }


if __name__ == "__main__":
    im = d.l.masks()[40]
    _, solutions = t.search()
    ordered = [ds for ds in solutions if max(ds[:7]) <= 4 and ascending(ds)]
    print("no eighths in 04 and ascending premises", ordered)
    for k in (5, 6):
        checks = list(distinguish(solutions, k, 2))
        print(
            k,
            "separating after one lost answer",
            len(checks),
            [tuple(i + 1 for i in sub) for sub in checks[:1]],
        )
    for passage in (solutions, list(filter(t.early, solutions))):
        print("solutions", len(passage))
        for k in (1, 2, 3):
            subsets = list(distinguish(passage, k))
            print(k, len(subsets), [tuple(i + 1 for i in sub) for sub in subsets[:3]])
        for preserve in (False, True):
            rows = list(trials(d.features(im, preserve=preserve), passage))
            print(
                "aspect",
                preserve,
                len(rows),
                "averages",
                {k: round(mean(float(r[k]) for r in rows), 4) for k in rows[0]},
            )
            print(
                "expected complete under uniform choice",
                sum(1 / r["open"] for r in rows),
            )
            for k in ("open", "visual", "joint", "proper", "all"):
                print(k, Counter(r[k] for r in rows))
