"""Sensitivity on page 40 and an independent gallery from 39.17."""

from collections import Counter
from itertools import product

import numpy as np

import digits157 as d

t = d.t


def simple(vec, reduce):
    fits = {k: v for row in t.ROWS for k, v in d.scores(vec, row, reduce).items()}
    ans = {k: max(v, key=v.get) for k, v in fits.items()}
    return sum(ans[k] == v for k, v in t.AGREED.items()), tuple(
        ans[k] for k in t.UNCERTAIN
    )


def jitter(im, preserve, reduce):
    return Counter(
        simple(d.features(im, shift, preserve), reduce)
        for shift in product(range(-2, 3), repeat=2)
    )


def sample(vec, row):
    """Exhaust every choice of one exemplar per class on the other two rows."""
    pools = [
        [i for i, v in t.AGREED.items() if v == name and t.LINES[i] != row]
        for name in t.DIGITS
    ]
    hist = Counter()
    for selection in product(*pools):
        scores = d.scores(vec, row, np.max, dict(zip(selection, t.DIGITS, strict=True)))
        ans = {i: max(fit, key=fit.get) for i, fit in scores.items()}
        hist[
            (
                sum(ans[i] == t.AGREED[i] for i in ans if i in t.AGREED),
                tuple(ans[i] for i in t.UNCERTAIN if i in ans),
            )
        ] += 1
    return hist


def compare(images, preserve=False, shift=(0, 0)):
    ref = {"n": {}, "d": {}}
    targets = {"n": {}, "d": {}}
    for line in (t.HERE / "parallel.tsv").read_text().splitlines():
        page, slot, role, label, *coords = line.split()
        vec = d.feature(images[int(page)], tuple(map(int, coords)), shift, preserve)
        if page == "39":
            ref[role][int(label)] = vec
        else:
            k = int(slot) - 1
            if role != "n" or t.NUMS[k] != int(label):
                raise ValueError("unexpected target")
            targets[role][k] = vec
    for k, vec in enumerate(d.features(images[40], shift, preserve)):
        if t.AGREED.get(k) != 2:
            targets["d"][k] = vec
    for role, by_slot in targets.items():
        for k, v in by_slot.items():
            scores = {name: float(v @ example) for name, example in ref[role].items()}
            correct = t.NUMS[k] if role == "n" else t.AGREED.get(k)
            yield role, k, correct, max(scores, key=scores.get), scores


def summary(matches):
    right = Counter()
    disputed = []
    for role, i, truth, pred, _ in matches:
        if truth is None:
            disputed.append(pred)
        else:
            right[role] += truth == pred
    return right["n"], right["d"], tuple(disputed)


if __name__ == "__main__":
    im = d.l.masks()
    for keep in (False, True):
        print("retain aspect", keep)
        vec = d.features(im[40], preserve=keep)
        for reduce in (np.max, np.mean):
            print(reduce.__name__, simple(vec, reduce), jitter(im[40], keep, reduce))
        for row in t.ROWS:
            hist = sample(vec, row)
            print(
                "one each",
                row,
                "n",
                hist.total(),
                "mean hits",
                round(sum(n * k for (k, _), n in hist.items()) / hist.total(), 3),
                hist,
            )
        a = list(compare(im, keep))
        print("previous photo", summary(a))
        for role, i, truth, pred, values in a:
            print(role, i + 1, truth, pred, {k: round(v, 4) for k, v in values.items()})
        print(
            "previous photo shifts",
            Counter(
                summary(compare(im, keep, s)) for s in product(range(-2, 3), repeat=2)
            ),
        )
