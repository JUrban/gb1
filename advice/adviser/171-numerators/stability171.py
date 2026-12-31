"""Exploratory check of crop stability and the two excluded digits."""

from collections import Counter

import cv2
import numpy as np

import top171 as a

s, h, m = a.s, a.h, a.m
OFFSETS = np.array(s.SHIFTS)


def multiple(crops, refs, labels):
    """Select one unique top digit with both gradient descriptors or pass."""

    def vectors(masks, keep):
        return np.stack([s.r.descriptor(mask, keep) for mask in masks])

    choices = []
    for keep in (False, True):
        scores = vectors(crops, keep) @ vectors(refs, keep).T
        best = scores.max(axis=1, keepdims=True)
        unique = (scores >= best - h.q.TOL).sum(axis=1) == 1
        choices.append(np.where(unique, labels[scores.argmax(axis=1)], 0))
    return np.where(choices[0] == choices[1], choices[0], 0)


def focus(page, box, refs):
    views = [s.views(page, box, sh)[0][:2] for sh in s.SHIFTS]
    raw, small = zip(*views, strict=True)
    results = [multiple(samples, refs, np.array([1, 3])) for samples in (raw, small)]
    print("Position 7. Offsets, votes (box, Small), ink removed, occupied edges")
    for sh, first, second, (before, after) in zip(
        s.SHIFTS, *results, views, strict=True
    ):
        dx, dy = sh
        x, y, u, v = box
        crop = page[y + dy : v + dy, x + dx : u + dx]
        edges = [crop[0], crop[-1], crop[:, 0], crop[:, -1]]
        touch = "".join(k for k, edge in zip("TBLR", edges, strict=True) if edge.any())
        print(
            sh,
            first,
            second,
            np.count_nonzero(before) - np.count_nonzero(after),
            touch or "-",
        )
    for view, votes in zip((raw, small), results, strict=True):
        distinct = {
            (patch.shape, patch.tobytes()): int(v)
            for patch, v in zip(view, votes, strict=True)
        }
        print("different masks by vote", Counter(distinct.values()))


def grid(page35, page40, show_focus=False):
    boxes = s.x.r.boxes()
    refs = [s.x.tight(page35, boxes[j], (0, 0)) for j in (0, 2, 4, 6)]
    _, windows = m.f.boxes()
    if show_focus:
        focus(page40, windows[6], refs[:2])
    crops = [s.views(page40, windows[i], sh)[0][1] for i in m.CLEAR for sh in s.SHIFTS]
    for size in (2, 4):
        labels = np.arange(1, 2 * size, 2)
        votes = multiple(crops, refs[:size], labels).reshape(
            len(m.CLEAR), len(s.SHIFTS)
        )
        yield size, dict(zip(m.CLEAR, votes, strict=True))


def fixed(results, votes, use):
    yes = {i: (v[use] == 1).all() for i, v in votes.items()}
    totals = Counter()
    for (name, kind, i, j), counts in results.items():
        if name == a.READERS[0]:
            totals[kind] += int(counts[2]) if yes[i] and yes[j] else 0
    return totals


def report(results, size, votes):
    print("number of classes", size, "columns 1,3,5,7,pass")
    for digit in (1, 3, 5, 7):
        subset = [v for i, v in votes.items() if m.f.NUMS[h.KEY[i]] == digit]
        print(digit, np.bincount(np.concatenate(subset), minlength=8)[[1, 3, 5, 7, 0]])
    length = np.abs(OFFSETS).sum(axis=1)
    for label, use in (
        ("center", length == 0),
        ("cross", (length == 0) | ((length == 2) & (OFFSETS == 0).any(axis=1))),
        ("all", np.ones(len(length), dtype=bool)),
    ):
        print(label, use.sum(), "accepted swaps", dict(fixed(results, votes, use)))


if __name__ == "__main__":
    cv2.setNumThreads(1)
    images = a.images()
    results, _ = a.run(*images)
    for size, votes in grid(images[0], images[2], show_focus=True):
        report(results, size, votes)
