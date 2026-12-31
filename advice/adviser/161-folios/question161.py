"""What if one could ask for the number of digits at one disputed spot?"""

from collections import Counter, defaultdict

import numpy as np

import folios161 as f

x = f.x
BASE = np.array(x.c.ORDER)
DOUBLE = BASE >= 10


def options():
    """Generate all replacement sets independently of the row scorer."""
    pool = {tuple(BASE)}
    for b in x.r.SLICES:
        old = set(BASE[b])
        for gone in old:
            for new in set(range(1, 12)) - old:
                page = BASE.copy()
                page[b] = sorted(old - {gone} | {new})
                pool.add(tuple(page))
    if len(pool) != 101:
        raise ValueError("unexpected candidate count")
    return np.array(sorted(pool))


PAGES = options()


def threshold(im, shift):
    wh = [ratio(x.tight(im, b, shift)) for b in x.r.boxes()[:11]]
    return (max(wh[:9]) + min(wh[9:])) / 2


def ratio(a):
    h, w = a.shape
    return w / h


def answer(trial, key, limit):
    # Last column contains aspect ratios moved with their score vectors.
    scores = trial[:, :11][np.arange(len(BASE)), PAGES - 1].sum(axis=1)

    def best(allowed):
        possible = np.where(allowed, scores, -np.inf)
        if np.count_nonzero(possible >= possible.max() - 1e-10) != 1:
            raise ValueError("tied best page")
        return PAGES[possible.argmax()]

    raw = best(True)
    differing = np.flatnonzero((raw >= 10) != DOUBLE)

    def exact(p):
        return int(np.array_equal(p, key))

    first = exact(raw)
    if not len(differing):
        return np.array([0, first, first, first, first])
    j = differing[0]
    choices = [trial[j, 11] >= limit, DOUBLE[j], key[j] >= 10]
    return np.array(
        [1, first, *[exact(best((PAGES[:, j] >= 10) == d)) for d in choices]]
    )


def all_cases(trial, limit):
    by_case = defaultdict(list)
    for ctrl in x.c.controls(trial):
        for i, xs, t in x.c.changed(ctrl):
            key = BASE.copy()
            key[x.r.SLICES[i]] = xs
            by_case[tuple(key)].append(answer(t, key, limit))
    if len(by_case) != 100:
        raise ValueError("unexpected number of alternatives")
    stats = {}
    for differs in False, True:
        cases = [
            np.mean(v, axis=0)
            for k, v in by_case.items()
            if np.any((np.array(k) >= 10) != DOUBLE) == differs
        ]
        stats[differs] = (len(cases), np.sum(cases, axis=0))
    return stats


def report(data, keep):
    images, photos, _ = data
    book = f.folios(images, photos, False)
    perfect = np.array(sum(x.r.l.reference(), ()))
    out = defaultdict(list)
    errors = Counter()
    print(
        "keep aspect",
        keep,
        "columns: asked, exact unaided, width, proof, correct answer",
    )
    for sh in x.r.SHIFTS:
        _, pages, targets = f.trial(*data, book, sh, False, keep)
        trial = np.column_stack((pages["loop"], [ratio(a) for a in targets]))
        limit = threshold(images[35], sh)
        out["real"].append(answer(trial, perfect, limit))
        for ctrl in x.c.controls(trial):
            out["intact"].append(answer(ctrl, BASE, limit))
            for dst, src in ((4, 13), (13, 4)):
                t = ctrl.copy()
                t[dst] = ctrl[src]
                key = BASE.copy()
                key[dst] = BASE[src]
                out[f"{BASE[dst]}→{BASE[src]}"].append(answer(t, key, limit))
                if dst == 13:
                    errors[x.c.verdict(t[:, :11])[:2]] += 1
        if sh == (0, 0):
            print("width threshold, 10 and 11", limit, trial[4, -1], trial[13, -1])
            swapped = next(x.c.controls(trial))
            swapped[13] = swapped[4]
            gain = x.r.proposals(swapped[:, :11], "set")
            print(
                "line 22 top four",
                [(round(g, 4), p[3]) for g, p in gain if p[3] != x.c.BASE[3]][:4],
            )
            for changed, (n, stats) in all_cases(trial, limit).items():
                print("digit count changes", changed, n, stats.round(3))
    for name, v in out.items():
        print(name, len(v), np.sum(v, axis=0))
    print("11→10 decisions", errors)


if __name__ == "__main__":
    data = f.inputs()
    for keep in False, True:
        report(data, keep)
