"""Paired crop intervention on page 40. No photographed answers enter the solver."""

import sys
from collections import defaultdict

import cv2
import numpy as np

import solve168 as q

sys.path.insert(0, str(q.HERE.parent / "167-strokes"))
import fraction167 as a

f, s = a.f, a.s
CENTER = s.SHIFTS.index((0, 0))
CLEAR = np.array(f.CLEAR)


def boxes():
    _, num = f.boxes()
    den = [
        tuple(map(int, line.split()[1:]))
        for line in (f.t.HERE / "digits.tsv").read_text().splitlines()
    ]
    return [part[i] for part in (num, den) for i in range(24)]


def views(image, bank, shift, keep):
    variants, _ = s.queries(image, boxes(), shift)
    return a.scores(variants[:2], bank, keep).transpose(0, 1, 3, 2).copy()


def grade(pred, ties):
    key = f.reference()[CLEAR]
    return (pred[:, CLEAR] == key) & ~ties[:, None]


def compare(images, keep):
    bank = a.galleries(images[39], keep)
    results = defaultdict(list)
    for shift in s.SHIFTS:
        for mode in views(images[40], bank, shift, keep):
            for name, pred, ties in q.solve(mode):
                results[name].append((grade(pred, ties), ties))
    for name, rows in results.items():
        hits, ties = zip(*rows, strict=True)
        yield (
            name,
            np.stack(hits).reshape(25, 2, 72, 22),
            np.stack(ties).reshape(25, 2, 72),
        )


def grouped_changes(hits):
    # Remove the method axis before reducing the shift and example axes.
    diff = hits[:, 1].astype(int) - hits[:, 0]
    return diff.sum(axis=(1, 2)), diff.sum(axis=(0, 2))


def report(hits, ties):
    print("ties", ties.sum(axis=(0, 2)))
    for part, h in (("center", hits[CENTER : CENTER + 1]), ("all", hits)):
        raw, clean = h[:, 0], h[:, 1]
        local = clean.astype(int) - raw.astype(int)
        exact = h.all(axis=-1)
        print(
            part,
            "mean / all-correct / fixed, spoiled fractions / fixed, spoiled tables",
            h.sum(axis=-1).mean(axis=(0, 2)).round(5),
            exact.sum(axis=(0, 2)),
            np.array([(local > 0).sum(), (local < 0).sum()]) / (len(h) * 72),
            [
                (~exact[:, 0] & exact[:, 1]).sum().item(),
                (exact[:, 0] & ~exact[:, 1]).sum().item(),
            ],
        )
    for unit, delta in zip(("shift", "examples"), grouped_changes(hits), strict=True):
        print(
            unit,
            "better/equal/worse",
            int((delta > 0).sum()),
            int((delta == 0).sum()),
            int((delta < 0).sum()),
        )


def singles(box, small):
    """Clean just the photographed numerator and denominator of position j."""
    base, ties = q.proof(box)
    if ties.any():
        raise ValueError("tied baseline in single interventions")
    before = grade(base, ties)
    for j in range(24):
        if np.array_equal(box[j], small[j]):
            continue
        one = box.copy()
        one[j] = small[j]
        pred, ties = q.proof(one)
        if ties.any():
            raise ValueError("tied single intervention")
        after = grade(pred, ties)
        delta = after.astype(int) - before.astype(int)
        direct = delta[:, CLEAR == j]
        other = delta[:, CLEAR != j]
        yield (
            j,
            np.array(
                [
                    (direct > 0).sum(),
                    (direct < 0).sum(),
                    (other > 0).sum(),
                    (other < 0).sum(),
                    (~before.all(axis=1) & after.all(axis=1)).sum(),
                    (before.all(axis=1) & ~after.all(axis=1)).sum(),
                ]
            ),
        )


def run():
    cv2.setNumThreads(1)
    images = f.d.l.masks()
    for keep in (False, True):
        print("aspect", keep)
        for name, hits, ties in compare(images, keep):
            print(name)
            report(hits, ties)
        print("single position / direct fixes and harms / elsewhere / whole tables")
        for j, v in singles(
            *views(images[40], a.galleries(images[39], keep), (0, 0), keep)
        ):
            print(j + 1, v)


if __name__ == "__main__":
    run()
