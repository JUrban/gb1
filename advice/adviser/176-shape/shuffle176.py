"""Exploratory control. Give each text mark every text mark's choice of 4."""

import numpy as np

import read176 as m

s, t = m.s, m.t


def cross(marks, photos, samples, banks):
    """Axis 0 is the mark to read. Axis 1 supplies only the choice of 4."""
    centers = samples[t.CENTER :: len(t.SHIFTS)]
    text = [i for i, r in enumerate(marks) if r.name.startswith("text")]
    groups = [s.c.groups(marks, photos, i) for i in text]
    ends = groups[0][1]
    if not all(g[1] == ends for g in groups):
        raise ValueError("need identical eligible examples of 4")
    size = np.stack([s.measurements(x) for x in centers])
    shape = np.stack([m.h.features(x) for x in centers])
    for bank, (refs, labels) in zip(s.BANKS, banks, strict=True):
        four = np.flatnonzero(labels == 4)
        w = m.h.selection(
            shape[text], shape[ends], np.stack([m.h.features(refs[j]) for j in four])
        )[-1]
        scores = m.a.scores([centers[i] for i in text], centers + list(refs))
        rsize = np.stack([s.measurements(x) for x in refs])
        table = []
        for k, (i, g) in enumerate(zip(text, groups, strict=True)):
            probs, values = [], []
            for d, idx in zip((2, 4, 8), g, strict=True):
                j = np.flatnonzero(labels == d)
                if d == 4:
                    probs.append(w[:, None, :])
                else:
                    own = s.weights(size[[i]], size[idx], rsize[j])[-1]
                    probs.append(np.broadcast_to(own, (len(text), *own.shape)))
                values.append(scores[:, k : k + 1, np.r_[idx, len(marks) + j]])
            votes = s.winners(values)
            outcomes = s.expectations(probs, votes, marks[i].digit)
            calls = s.expectations(probs, votes, 4)[:, :, 0]
            table.append(np.dstack((outcomes, calls))[:, 0, :])
        yield bank, text, np.stack(table)


def report(data):
    for name, ix, x in cross(*data):
        print(name, "right wrong skip calls-of-4")
        for flag in [True, False]:
            keep = [(data[0][i].digit == 4) == flag for i in ix]
            print("text 4" if flag else "text other")
            for label, v in [
                ("own", x[np.arange(len(ix)), np.arange(len(ix))]),
                ("shuffled", x.mean(axis=1)),
            ]:
                print(label, v[keep].sum(0).round(4))


if __name__ == "__main__":
    report(m.inputs())
