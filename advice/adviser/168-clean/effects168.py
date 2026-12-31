"""Follow-up on the fourth fraction and the residual errors with free returns."""

from collections import Counter

import cv2
import numpy as np

import clean168 as m


def contrast(before, after):
    delta = after.astype(int) - before.astype(int)
    for direction, sign in (("fixed", 1), ("spoiled", -1)):
        counts = (delta == sign).sum(axis=0)
        print(
            direction,
            {
                int(j) + 1: int(count)
                for j, count in zip(m.CLEAR, counts, strict=True)
                if count
            },
        )


def fourth(box, small):
    for rest, base in (("Box", box), ("Small", small)):
        readings = []
        for source in (box, small):
            one = base.copy()
            one[3] = source[3]
            pred, ties = m.q.proof(one)
            if ties.any():
                raise ValueError("tied proof")
            readings.append(m.grade(pred, ties))
        print("all other crops", rest, "with position 4 switched to Small")
        contrast(*readings)


def remaining(image, bank, keep):
    adjacent, pool = m.q.linked()
    shifts = Counter()
    assignments = Counter()
    changes = Counter()
    for shift in m.s.SHIFTS:
        _, ink = m.views(image, bank, shift, keep)
        scores = m.q.totals(ink, np.arange(24), pool)
        if m.q.tied(scores).any():
            raise ValueError("tied arrangement")
        index = scores.argmax(axis=0)
        pred = pool[index]
        failures = ~m.grade(pred, np.zeros(len(index), dtype=bool)).all(axis=1)
        if not np.array_equal(failures, index >= len(adjacent)):
            raise ValueError(
                "check correspondence between errors and nonadjacent returns"
            )
        for i in np.flatnonzero(failures):
            shifts[shift] += 1
            arrangement = list(m.q.ret.reassign())[index[i] // len(adjacent)]
            assignments[
                tuple(int(j) + 1 for j in np.flatnonzero(arrangement != np.arange(24)))
            ] += 1
            different = m.CLEAR[pred[i, m.CLEAR] != m.f.reference()[m.CLEAR]]
            changes[tuple(int(j) + 1 for j in different)] += 1
    print("failures by shift", dict(shifts))
    print("reassigned slots", dict(assignments), "errors", dict(changes))


if __name__ == "__main__":
    cv2.setNumThreads(1)
    images = m.f.d.l.masks()
    for keep in (False, True):
        print("aspect", keep)
        bank = m.a.galleries(images[39], keep)
        fourth(*m.views(images[40], bank, (0, 0), keep))
        remaining(images[40], bank, keep)
