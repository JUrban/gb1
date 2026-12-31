"""Test the digit cues in 159's argument reader and simulated controls."""

from collections import Counter, defaultdict

import numpy as np

import index160 as x

c, r = x.c, x.r
# Duplicate the other written ending in each simulation, one at a time.
SWAPS = ((0, (1, 5, 6, 9, 11)), (3, (4, 10)))
VETO = "veto"


def decide(s, veto):
    j, xs, n = c.verdict(s)
    if veto and (j, xs) in SWAPS:
        return None, (), 0
    return j, xs, n


def trials(s, veto=False):
    """Match 159's case weighting. Group multi-position cases together."""
    by_case = defaultdict(list)
    for control in c.controls(s):
        for i, xs, altered in c.changed(control):
            j, pred, n = decide(altered, veto)
            right = j == i
            exact = right and pred == xs
            by_case[i, xs].append(
                [right, exact, n >= 2, right and n >= 2, exact and n >= 2]
            )
    scores = defaultdict(list)
    for (i, xs), runs in by_case.items():
        distance = sum(a != b for a, b in zip(xs, c.BASE[i], strict=True))
        scores[1 if distance == 1 else 2].append(np.mean(runs, axis=0))
    if len(scores[1]) != 45 or len(scores[2]) != 55:
        raise ValueError("control inventory changed")
    return {k: np.sum(v, axis=0) for k, v in scores.items()}


def observe(s, key, veto=False):
    out = Counter()
    out["increasing"] = int(r.predict(s, "increasing") == key)
    i, xs, n = decide(s, veto)
    out["real"] = int((i, xs) == (1, key[1]))
    out["real2"] = int(out["real"] and n >= 2)
    for control in c.controls(s):
        j, pred, n = decide(control, veto)
        if j is not None:
            out["false"] += 1
            out["false2"] += int(n >= 2)
            out["row" + str(19 + j) if (j, pred) in SWAPS else "other"] += 1
        for (i, xs), (dst, src) in zip(SWAPS, ((4, 13), (13, 4)), strict=True):
            changed = control.copy()
            changed[dst] = control[src]
            j, pred, n = decide(changed, veto)
            if (j, pred) == (i, xs):
                out["hit" + str(19 + i)] += 1
                out["hit2"] += int(n >= 2)
    return out


def transfer(methods, donors, shift):
    """Replace one occurrence with the scores of another handwritten 11."""
    counts = Counter()
    for (p, n, left), scores in donors:
        for name, vec in scores.items():
            for control in c.controls(methods[name]):
                good, bad = control.copy(), control.copy()
                good[13] = vec
                bad[4] = vec
                intact, changed = c.verdict(good)[:2], c.verdict(bad)[:2]
                counts[p, name, "false"] += int(intact[0] is not None)
                counts[p, name, "hit"] += int(changed == SWAPS[0])
                if shift == (0, 0):
                    print(
                        "transfer", p, n, left, name, 1 + vec.argmax(), intact, changed
                    )
    return counts


def report(images, marks, photos, key, keep):
    totals = defaultdict(Counter)
    center = {}
    transfers = Counter()
    remaining = Counter()
    digits = {}
    for shift in r.SHIFTS:
        digits[shift], methods, donors = x.evaluate(images, marks, photos, shift, keep)
        transfers.update(transfer(methods, donors, shift))
        for ctrl in c.controls(methods["loop"]):
            j, pred, _ = c.verdict(ctrl)
            if j is not None:
                remaining[shift, 19 + j, pred] += 1
        for name, s in {**methods, VETO: methods["base"]}.items():
            veto = name == VETO
            obs = observe(s, key, veto)
            totals[name].update(obs)
            if shift == (0, 0):
                center[name] = trials(s, veto)
                print("center", name, s[[4, 13], 9:11].round(4).ravel(), obs)
    x.report(digits)
    print("remaining loop alarms", remaining)
    for p in (35, 83, 86):
        for name in ("base", "loop", "cos"):
            print(
                "new 11s, false and hit",
                p,
                name,
                transfers[p, name, "false"],
                transfers[p, name, "hit"],
            )
    fields = [
        "increasing",
        "real",
        "real2",
        "false",
        "row19",
        "row22",
        "other",
        "false2",
        "hit19",
        "hit22",
        "hit2",
    ]
    print("preserve aspect", keep)
    print("all shifts", *fields)
    for name, obs in totals.items():
        print(name, *[obs[k] for k in fields])
    print("center: row, exact, two votes, row with two votes, exact with two votes")
    for name, counts in center.items():
        print(
            name,
            "1:",
            counts[1].round(3),
            "2+:",
            counts[2].round(3),
            "total:",
            (counts[1] + counts[2]).round(3),
        )


if __name__ == "__main__":
    images = x.masks()
    marks = x.marks()
    photos = x.f.pages()
    key = r.l.reference()
    print(
        "development leaves and subscript counts",
        len(photos),
        Counter(v for _, _, v in x.inventory()),
    )
    for keep in False, True:
        report(images, marks, photos, key, keep)
