"""Exploratory control. Exchange photographs of equal halves, then reverse premises."""

from collections import defaultdict

import cv2
import numpy as np

import margin169 as g

m, q = g.m, g.q


def controls():
    key = m.f.reference()
    # Position 13 accounted for most of the original false alarms.
    if key[12] != 4:
        raise ValueError("check page numbering")
    for donor in m.CLEAR[key[m.CLEAR] == 4]:
        ids = np.arange(24)
        ids[[12, donor]] = ids[[donor, 12]]
        yield int(donor) + 1, "unchanged", ids
        rev = ids.copy()
        rev[[11, 12]] = rev[[12, 11]]
        yield int(donor) + 1, "reversed", rev


def run(images):
    banks = [m.a.galleries(images[39], k) for k in (False, True)]
    data = defaultdict(list)
    for sh in m.s.SHIFTS:
        inks = [
            m.views(images[40], bank, sh, bool(k))[1] for k, bank in enumerate(banks)
        ]
        bases = list(map(g.a.totals, inks))
        for donor, case, ids in controls():
            pair = [
                g.gain(ink, base, ids) for ink, base in zip(inks, bases, strict=True)
            ]
            for mode, one, strict, delta in g.modes(*pair):
                key = m.f.reference()[ids]
                exact = [
                    (page[:, m.CLEAR] == key[m.CLEAR]).all(axis=1)
                    for page in (one, strict)
                ]
                data[mode, donor, case].append(np.stack([delta, *exact]))
    return {k: np.concatenate(v, axis=1) for k, v in data.items()}


def report(data):
    print("donor / unchanged: raw flags, gated flags, gated exact / same for reversal")
    for mode in ("square", "aspect", "both square", "both aspect"):
        limit = np.sort(data[mode, 13, "unchanged"][0])[-91]
        print(mode, "cutoff from original", limit)
        for donor, case, _ in controls():
            if case != "unchanged":
                continue
            values = []
            for change in ("unchanged", "reversed"):
                gain, one, strict = data[mode, donor, change]
                flags = gain > limit + q.TOL
                values.extend(
                    [
                        int((gain > q.TOL).sum()),
                        int(flags.sum()),
                        int(np.where(flags, one, strict).sum()),
                    ]
                )
            print(donor, *values)


if __name__ == "__main__":
    cv2.setNumThreads(1)
    report(run(m.f.d.l.masks()))
