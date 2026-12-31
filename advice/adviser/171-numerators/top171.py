"""Check a proposed (1/2, 1/4) against two isolated numerators."""

import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "170-holdout"))
import hold170 as h

m, s = h.m, h.m.s
DONORS = m.CLEAR[h.KEY[m.CLEAR] == 6]
READERS = ("35 gradients", "39 gradients", "39 masks")


def examples(page35, page39, index):
    """One pair per proof gallery. The page 35 pair never varies."""
    tight = s.x.tight
    a = [tight(page35, s.x.r.boxes()[i], (0, 0)) for i in (0, 2)]
    boxes = m.f.boxes()[0]
    b = [tight(page39, boxes[k], (0, 0)) for k in sorted(boxes)]
    pairs = index[:, [1, 3]]
    unique = np.unique(pairs, axis=0, return_index=True)[1]
    if len(unique) != 6:
        raise ValueError("expected two ones and three threes")
    galleries = []
    for source, ids, feature in (
        (a, np.array([[0, 1]]), s.r.descriptor),
        (b, pairs, s.r.descriptor),
        (b, pairs, s.x.feature),
    ):
        banks = []
        for keep in (False, True):
            vectors = np.stack([feature(mask, keep) for mask in source])
            banks.append(vectors[ids[:, 0]] - vectors[ids[:, 1]])
        galleries.append((feature, banks))
    return galleries, unique


def read(crops, gallery):
    """No denominators, layout, key or proposed reading. One vote per crop and pair."""
    feature, banks = gallery
    scores = np.stack(
        [
            np.stack([feature(mask, bool(k)) for mask in crops]) @ bank.T
            for k, bank in enumerate(banks)
        ]
    )
    return np.select(
        [(scores > h.q.TOL).all(axis=0), (scores < -h.q.TOL).all(axis=0)],
        [1, 3],
        default=0,
    )


def decide(first, second):
    # 1 supports two ones, -1 objects, 0 passes.
    return np.select(
        [(first == 3) | (second == 3), (first == 1) & (second == 1)], [-1, 1], default=0
    )


def cases():
    """Each batch has a common background across its two or five rows."""
    for i, j in h.FOLDS:
        stable, reverse = h.sources((i, j))[-2:]
        trials = [("intact", i, j, stable), ("reverse", i, j, reverse)]
        if j == h.PAIR[1]:
            for donor in DONORS:
                changed = stable.copy()
                changed[h.PAIR[1]] = donor
                trials.append(("replace", i, donor, changed))
        yield trials


def proposals(ink, tables):
    rows, cut = h.candidates(True)
    one, strict, gain = h.search(ink, tables, True)
    if (one < 0).any() or (strict < 0).any():
        raise ValueError("tied order prediction")
    anywhere = gain > h.q.TOL
    here = anywhere & (one // cut == 1)
    claim = here & (rows[one][:, :, h.PAIR] == [4, 2]).all(axis=2)
    return np.stack([anywhere, here, claim], axis=-1)


def run(page35, page39, page40):
    bank = m.a.galleries(page39, False)
    galleries, unique = examples(page35, page39, bank[1])
    _, numerators = m.f.boxes()
    boxes = [numerators[i] for i in m.CLEAR]
    positions = {j: i for i, j in enumerate(m.CLEAR)}
    results, isolated = Counter(), Counter()
    for shift in s.SHIFTS:
        crops = [s.views(page40, b, shift)[0][1] for b in boxes]
        votes = [read(crops, g) for g in galleries]
        for name, v in zip(READERS, votes, strict=True):
            # Drop repeats of the same example pair across the 72 galleries.
            for j, row in zip(m.CLEAR, v, strict=True):
                chosen = row if len(row) == 1 else row[unique]
                isolated[name, j] += np.bincount(chosen, minlength=4)[[1, 3, 0]]
        ink = m.views(page40, bank, shift, False)[1]
        for trials in cases():
            tables = np.stack([t[-1] for t in trials])
            for (kind, i, j, ids), pred in zip(
                trials, proposals(ink, tables), strict=True
            ):
                a, b = (positions[ids[k]] for k in h.PAIR)
                claim = pred[:, 2]
                for name, v in zip(READERS, votes, strict=True):
                    verdict = decide(v[a], v[b])
                    split = [(claim & (verdict == value)).sum() for value in (1, -1, 0)]
                    results[name, kind, i, j] += np.r_[pred.sum(axis=0), split]
    return results, isolated


def report(results, isolated):
    print("Any swap, here, specific claim, supported, opposed, pass")
    for name in READERS:
        print(name)
        for kind in ("intact", "reverse", "replace"):
            subset = {
                (i, j): v
                for (reader, trial, i, j), v in results.items()
                if name == reader and kind == trial
            }
            counts = np.stack(list(subset.values()))
            good = counts[:, 3] >= 1710 if kind == "reverse" else counts[:, 3] <= 90
            print(
                kind,
                "total",
                counts.sum(axis=0),
                "support range",
                counts[:, 3].min(),
                counts[:, 3].max(),
                "pass target",
                good.sum(),
                "/",
                len(counts),
            )
            if kind == "replace":
                for j in DONORS:
                    print(
                        "donor",
                        j + 1,
                        "original quarter",
                        subset[h.PAIR[0], j],
                        "all quarters",
                        sum(v for (a, b), v in subset.items() if b == j),
                    )
        print("Isolated votes: 1, 3, pass")
        for label in (1, 3, 5, 7):
            group = {
                j: isolated[name, j] for j in m.CLEAR if m.f.NUMS[h.KEY[j]] == label
            }
            print(label, "n", len(group), "votes", sum(group.values()))
            if label in (1, 3):
                print("by position", {int(j + 1): v.tolist() for j, v in group.items()})


def images():
    photos = m.f.d.l.f.pages()
    if len({photos[p] for p in (35, 39, 40)}) != 3:
        raise ValueError("overlapping development photographs")
    pages = m.f.d.l.masks()
    return s.x.r.mask(), pages[39], pages[40]


if __name__ == "__main__":
    cv2.setNumThreads(1)
    report(*run(*images()))
