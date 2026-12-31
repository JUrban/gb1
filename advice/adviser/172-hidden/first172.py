"""Exploratory. Does one digit distinguish (1/2, 1/4) from all seven rivals?"""

import cv2
import numpy as np

import bottom172 as b

x, m, s = b.x, b.m, b.s


def rivals(pairs):
    """Count pairs sharing each single digit of the proposed swap."""
    target = (4, 2)
    return [
        sum(int(digits[p[j]] == digits[target[j]]) for p in pairs)
        for j in (0, 1)
        for digits in (m.f.NUMS, m.f.DENS)
    ]


def read(page35, page40):
    """Ask about the first denominator alone, without first selecting proposals."""
    refs = [s.x.tight(page35, s.x.r.boxes()[i], (0, 0)) for i in (1, 3, 7)]
    boxes = m.boxes()
    crops = [
        s.views(page40, boxes[j + 24], sh)[0][1] for j in b.SLOTS for sh in s.SHIFTS
    ]
    votes = b.o.z.multiple(crops, refs, np.array([2, 4, 8]))
    return dict(zip(b.SLOTS, votes.reshape(len(b.SLOTS), len(s.SHIFTS)), strict=True))


if __name__ == "__main__":
    cv2.setNumThreads(1)
    pairs = x.pair_set(dict(x.completions())["proof"][:, x.PAIR])
    print("Matches for each single digit of (1/2,1/4)", rivals(pairs))
    p35, _, p40 = b.o.a.images()
    answers = read(p35, p40)
    print("Position, eighths, votes for 2, 4, 8, pass")
    for j, v in answers.items():
        print(j + 1, b.h.KEY[j], *np.bincount(v, minlength=9)[[2, 4, 8, 0]])
