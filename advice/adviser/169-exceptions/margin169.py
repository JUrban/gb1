"""Exploratory. Calibrate the gain cutoff on the unchanged page only."""

from collections import Counter, defaultdict

import cv2
import numpy as np

import trial169 as a

t, m, q = a.t, a.m, a.q


def gain(ink, base, ids):
    rows, cut = t.pool()
    score = base.copy()
    for j in np.flatnonzero(ids != np.arange(24)):
        labels = rows[:, j] - 1
        score += ink[ids[j], labels] - ink[j, labels]
    best = score.argmax(axis=0)
    strict = score[:cut].argmax(axis=0)
    if q.tied(score).any() or q.tied(score[:cut]).any():
        raise ValueError("tied maximum")
    return rows[best], rows[strict], score.max(axis=0) - score[:cut].max(axis=0)


def modes(square, aspect):
    yield "square", *square
    yield "aspect", *aspect
    agree = (square[0] == aspect[0]).all(axis=1)
    common = np.where(agree, np.minimum(square[2], aspect[2]), 0)
    # Fall back to the matching strict winner on each side.
    yield "both square", square[0], square[1], common
    yield "both aspect", aspect[0], aspect[1], common


def sample(images):
    cases = list(t.cases())
    banks = [m.a.galleries(images[39], k) for k in (False, True)]
    alarms = defaultdict(Counter)
    data = defaultdict(list)
    for sh in m.s.SHIFTS:
        inks = [
            m.views(images[40], bank, sh, bool(k))[1] for k, bank in enumerate(banks)
        ]
        bases = list(map(a.totals, inks))
        for i, case in enumerate(cases):
            pair = [
                gain(ink, base, case.sources)
                for ink, base in zip(inks, bases, strict=True)
            ]
            for mode, one, strict, delta in modes(*pair):
                if case.name == "original":
                    for row in one[delta > q.TOL]:
                        error = tuple(
                            (int(j) + 1, int(row[j]))
                            for j in m.CLEAR
                            if row[j] != case.key[j]
                        )
                        alarms[mode][error] += 1
                valid = [
                    (row[:, m.CLEAR] == case.key[m.CLEAR]).all(axis=1)
                    for row in (one, strict)
                ]
                data[mode, i].append(np.stack([delta, *valid]))
    return data, alarms


def report(data, alarms):
    for mode, counts in alarms.items():
        threshold = np.sort(np.concatenate(data[mode, 0], axis=1)[0])[-91]
        print(
            mode,
            "threshold",
            threshold,
            "original wrong positions and readings in eighths",
            counts,
        )
        rates = defaultdict(lambda: np.zeros(4))
        for i, case in enumerate(t.cases()):
            gain_, one, strict = np.concatenate(data[mode, i], axis=1)
            row = []
            for limit in (0, threshold):
                flags = gain_ > limit + q.TOL
                row.extend((flags.mean(), np.where(flags, one, strict).mean()))
            rates[case.name] += case.weight * np.array(row)
        rates["all changes"] = np.mean(
            [v for name, v in rates.items() if name.startswith("replace")], axis=0
        )
        print("flag exact / thresholded flag exact")
        for name, v in rates.items():
            print(name, v.round(6))


if __name__ == "__main__":
    cv2.setNumThreads(1)
    report(*sample(m.f.d.l.masks()))
