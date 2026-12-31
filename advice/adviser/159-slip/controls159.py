"""Simulate an intact argument and all one-premise exceptions with real score vectors."""

from collections import Counter, defaultdict

import numpy as np

import lists159 as l
import read159 as r

BASE = tuple(l.support(i) for i in r.ROWS)
ORDER = sum(BASE, ())
# Zero-based indices into the original 14 crops. Index 8 is the last of row 20.
SIXES = (2, 11)


def controls(s):
    for donor in SIXES:
        yield s[[0, 1, 2, 3, 4, 5, donor, 6, 7, 9, 10, 11, 12, 13]]


def changed(control):
    for i, b in enumerate(r.SLICES):
        for xs in l.menu(i, "set"):
            if xs == BASE[i]:
                continue
            (removed,) = set(BASE[i]) - set(xs)
            (added,) = set(xs) - set(BASE[i])
            sources = [j for j, v in enumerate(ORDER) if v == added]
            for j in sources:
                keep = [k for k in range(b.start, b.stop) if ORDER[k] != removed]
                ids = sorted(keep + [j], key=ORDER.__getitem__)
                altered = control.copy()
                altered[b] = control[ids]
                yield i, xs, altered


def verdict(s):
    """Return zero-based row, tuple and number of individually favorable positions."""
    pages = r.winners(s, "set")
    if len(pages) != 1:
        raise ValueError("tied readings on control")
    for i, (xs, b) in enumerate(zip(pages[0], r.SLICES, strict=True)):
        if xs != BASE[i]:
            gains = [
                row[x - 1] - row[t - 1]
                for row, x, t in zip(s[b], xs, BASE[i], strict=True)
            ]
            return i, xs, sum(int(x > 1e-10) for x in gains)
    return None, (), 0


def audit(s):
    by_case = defaultdict(list)
    for control in controls(s):
        for i, xs, altered in changed(control):
            j, pred, n = verdict(altered)
            row = i == j
            exact = row and xs == pred
            by_case[i, xs].append(
                [row, exact, n >= 2, row and n >= 2, exact and n >= 2]
            )
    out = defaultdict(list)
    for (i, xs), runs in by_case.items():
        distance = sum(x != y for x, y in zip(xs, BASE[i], strict=True))
        # Equal weight per alternative after averaging the two controls
        # and the actual exemplars for each added index.
        out[distance].append(np.mean(runs, axis=0))
    return out


def report(im):
    for keep in (False, True):
        samples = [r.scores(im, keep, shift) for shift in r.SHIFTS]
        print("keep aspect", keep)
        for title, cases in (
            ("real", samples),
            ("clean", [c for s in samples for c in controls(s)]),
        ):
            flags = Counter(verdict(c) for c in cases)
            print(
                title,
                "choices",
                flags,
                "two or more",
                sum(v for (_, _, n), v in flags.items() if n >= 2),
            )
        s = r.scores(im, keep)
        print(
            "original individual gains",
            np.round(
                [
                    row[x - 1] - row[t - 1]
                    for row, x, t in zip(s[5:9], l.reference()[1], BASE[1], strict=True)
                ],
                5,
            ),
        )
        print("clean centered", [verdict(c) for c in controls(s)])
        results = audit(s)
        all_cases = [case for cases in results.values() for case in cases]
        print(
            "distance, cases, mean row, exact, two votes, row with two votes, exact with two votes"
        )
        for d, values in sorted(results.items()) + [("all", all_cases)]:
            print(d, len(values), np.round(np.mean(values, axis=0), 4))


if __name__ == "__main__":
    report(r.mask())
