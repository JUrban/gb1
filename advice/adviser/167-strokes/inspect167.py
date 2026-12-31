"""Exploratory checks after seeing 35.19's missing 1 and 40's fraction gains."""

import random
from collections import Counter, defaultdict

import cv2
import numpy as np

import fraction167 as a
import strokes167 as s


def parts(image, j, shift):
    x, y, u, v = s.x.r.boxes()[11 + j]
    dx, dy = shift
    w, h = u - x, v - y
    pad = max(w, h)
    x, y = x + dx, y + dy
    field = image[y - pad : y + h + pad, x - pad : x + w + pad]
    ids, size = s.components(field)
    inside = np.bincount(ids[pad:-pad, pad:-pad].ravel(), minlength=len(size))
    return [(int(inside[i]), int(size[i])) for i in range(1, len(size)) if inside[i]]


def restore(matrices):
    """Replace one query score vector throughout, including each of its copies."""
    variants = []
    for method, slot in ((3, 4), (1, 6)):
        mat = matrices[method].copy()
        mat[slot] = matrices[0, slot]
        variants.append(mat)
    return np.stack(variants)


def diagnose(image, votes):
    import score166 as old

    rng = random.Random(167)
    cases = list(s.n.cases())
    for sh in ((0, 0), (-2, -2), (-1, -2)):
        for j in (4, 6, 12):
            print("shift, slot, inside / field", sh, j, parts(image, j, sh))
    print(
        "different joint responses with Small",
        np.count_nonzero(
            np.where(votes[:, 0, :, 0] == votes[:, 0, :, 1], votes[:, 0, :, 0], 0)
            != np.where(votes[:, 1, :, 0] == votes[:, 1, :, 1], votes[:, 1, :, 0], 0)
        ),
    )
    for k in range(2):
        results = defaultdict(lambda: np.zeros(3))
        failures = Counter()
        for sh, answers in zip(s.SHIFTS, votes[:, 1], strict=True):
            variants, _ = s.queries(image, s.x.r.boxes()[11:], sh)
            mats = s.matrices(image, sh, variants, k)
            saved = restore(mats)
            calls = np.pad(answers, ((0, 0), (0, 1)))
            for group, ids, key, w in cases:
                pages = s.rank(saved, ids)
                scores = mats[0, ids, s.n.q.PAGES - 1].sum(axis=-1)
                _, stats = old.trial(scores, calls, ids, key, rng)
                hits = np.r_[
                    (pages == key).all(axis=1), stats[old.METHODS.index("names"), 0]
                ]
                results[group] += hits * (
                    w / len(s.SHIFTS) if group == "changed" else 1
                )
                if group != "changed":
                    for name, row in zip(s.MODES, s.rank(mats, ids), strict=True):
                        if not np.array_equal(row, key):
                            diff = tuple(
                                (int(ids[j]), int(row[j]))
                                for j in np.flatnonzero(row != key)
                            )
                            failures[group, name, diff] += 1
        print(
            "keep",
            bool(k),
            "Complete restore 10 / Small restore 7 / Box with Small answers",
        )
        for group, res in results.items():
            print(group, res.round(5))
        print("failed controls by slot and prediction", dict(failures))


def paired(hits):
    for k in range(2):
        # Compare Small with Box within each of the 72 gallery choices.
        gains = (hits[:, k, 1].astype(int) - hits[:, k, 0]).sum(axis=1)
        for tag, delta in (
            ("center", gains[s.SHIFTS.index((0, 0))]),
            ("average", gains.mean(axis=0)),
        ):
            print(
                "keep",
                bool(k),
                tag,
                "min, max, galleries ahead/equal/behind",
                delta.min(),
                delta.max(),
                (delta > 0).sum(),
                (delta == 0).sum(),
                (delta < 0).sum(),
            )
        print("placements with higher mean", int((gains.mean(axis=1) > 0).sum()))


if __name__ == "__main__":
    cv2.setNumThreads(1)
    image = s.x.r.mask()
    diagnose(image, s.proof(image)[2])
    paired(a.transfer(a.f.d.l.masks())[0])
