"""Compare page 40 to a labeled example of each digit on page 39."""

import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "157-fractions"))
import digits157 as d

t = d.t
DIGITS = (1, 2, 3, 4, 5, 7, 8)
PRIMARY = (6, 6, 17, 17, 6, 17, 17)
FRACTIONS = tuple(Fraction(x, 8) for x in range(8))
NUMS = np.array([f.numerator for f in FRACTIONS])
DENS = np.array([f.denominator for f in FRACTIONS])
CLEAR = tuple(i for i in range(24) if i not in t.UNCERTAIN)


def reference():
    return np.array(
        [8 * n // int(v.strip("[]")) for n, v in zip(t.NUMS, t.KEY, strict=True)]
    )


def boxes():
    source = {}
    target = {}
    for line in (HERE / "preceding.tsv").read_text().splitlines():
        row, label, *coords = map(int, line.split())
        source[row, label] = coords
    for line in (t.HERE / "parallel.tsv").read_text().splitlines():
        page, slot, role, label, *coords = line.split()
        if page == "39":
            source[int(slot), int(label)] = list(map(int, coords))
        elif page == "40" and role == "n":
            target[int(slot) - 1] = list(map(int, coords))
        else:
            raise ValueError(line)
    for line in (HERE / "remaining.tsv").read_text().splitlines():
        slot, *coords = map(int, line.split())
        target[slot - 1] = coords
    if len(source) != 14 or sorted(target) != list(range(24)):
        raise ValueError("missing examples or targets")
    return source, target


def galleries(images, preserve):
    source, target = boxes()
    num = np.stack(
        [d.feature(images[40], target[i], preserve=preserve) for i in range(24)]
    )
    den = d.features(images[40], preserve=preserve)
    by_class = {}
    for (r, label), box in source.items():
        ex = d.feature(images[39], box, preserve=preserve)
        by_class[r, label] = (num if label % 2 else den) @ ex
    choices = [sorted(r for r, x in source if x == label) for label in DIGITS]
    for rows in product(*choices):
        sim = {x: by_class[r, x] for r, x in zip(rows, DIGITS, strict=True)}
        scores = np.full((24, 8), -np.inf)
        for x in range(1, 8):
            scores[:, x] = sim[NUMS[x]] + sim[DENS[x]]
        yield rows, scores


def total(slots, values, scores):
    out = np.zeros(len(values))
    for i, col in zip(slots, values.T, strict=True):
        out += scores[i, col]
    return out


def ranking(slots, values, sums, indices, eligible):
    """Top reading, then loss and first differing slot of nearest eligible rival."""
    fits = sums[indices]
    best = fits.argmax()
    row = values[indices[best]]
    check = np.array([i in eligible for i in slots])
    # Skip competitors changing only disputed digits. For a tie among
    # nearest rivals ask the first changed eligible slot across all of them.
    fits[best] = -np.inf
    while check.any():
        nxt = fits.argmax()
        if not np.isfinite(fits[nxt]):
            break
        loss = sums[indices[best]] - fits[nxt]
        if loss < 1e-10:
            raise ValueError("co-optimal readings")
        tied = np.flatnonzero(fits >= fits[nxt] - 1e-10)
        changed = np.any(row != values[indices[tied]], axis=0)
        diff = np.flatnonzero(check & changed)
        if diff.size:
            return row, (loss, int(slots[diff[0]]))
        fits[tied] = -np.inf
    return row, (np.inf, None)


def read(factors, scores):
    """Memoize partial searches shared by the three question policies."""
    searches = []
    for slots, values in factors:
        sums = total(slots, values, scores)
        searches.append((slots, values, sums, {(): np.arange(len(values))}, {}))

    def search(answers):
        prediction = np.zeros(24, dtype=int)
        gaps = []
        for slots, values, sums, lookup, cache in searches:
            local = tuple((i, x) for i, x in answers if i in slots)
            for k, (i, x) in enumerate(local):
                prefix = local[: k + 1]
                if prefix not in lookup:
                    ids = lookup[local[:k]]
                    j = int(np.flatnonzero(slots == i)[0])
                    lookup[prefix] = ids[values[ids, j] == x]
            if local not in cache:
                eligible = set(CLEAR) - dict(local).keys()
                cache[local] = ranking(slots, values, sums, lookup[local], eligible)
            prediction[slots], gap = cache[local]
            gaps.append(gap)
        return prediction, min(gaps)

    return search


def question_paths(factors, scores, key):
    search = read(factors, scores)
    initial, _ = search(())
    yield "initial", initial, ()
    sorted_scores = np.sort(scores, axis=1)
    ink_gap = sorted_scores[:, -1] - sorted_scores[:, -2]
    for policy in ("proof", "ink", "order"):
        answers = ()
        trace = []
        for _ in range(3):
            pred, (loss, suggested) = search(answers)
            available = set(CLEAR) - dict(answers).keys()
            if policy == "proof":
                if suggested is None:
                    break
                i = suggested
            elif policy == "ink":
                i = min(available, key=lambda j: (ink_gap[j], j))
            else:
                i = min(available)
            answers += ((i, int(key[i])),)
            after, _ = search(answers)
            trace.append((i, loss if policy == "proof" else ink_gap[i], pred[i], after))
        yield policy, search(answers)[0], tuple(trace)
