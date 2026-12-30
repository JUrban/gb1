"""Post-score check. Which names survive every placement in both windows?"""

import numpy as np

import ink146 as ink
import repeat146 as r


def invariant(scores, answers):
    # An example is possible if, at its best position, it beats each rival
    # at the rival's worst position. Ties follow request order.
    best = scores.max(-1)
    worst = scores.min(-1)
    possible = np.ones(best.shape, bool)
    for j in range(len(answers)):
        possible[:, j] = (best[:, j, None] > worst[:, :j]).all(1) & (
            best[:, j, None] >= worst[:, j + 1 :]
        ).all(1)
    primary = answers[possible.argmax(1)]
    stable = ~(possible & (answers != primary[:, None])).any(1)
    return np.where(stable, primary, "")


def check(panel):
    q, ok = panel.questions, panel.recipients
    y = panel.y[ok]
    a = panel.y[q]
    missing = ~np.isin(y, a)
    matrices = dict(ink.methods(ink.fixed(panel)))
    print("n", len(y), "missing", int(missing.sum()))
    for radius in (2, 5):
        for size in ("one", "five"):
            wide, narrow = [
                invariant(r.crop(matrices[k + "-" + size][ok], radius), a)
                for k in ("wide", "narrow")
            ]
            joint = np.where(wide == narrow, wide, "")
            for name, z in (("wide", wide), ("narrow", narrow), ("joint", joint)):
                selected = z != ""
                print(
                    radius,
                    size,
                    name,
                    "accepted right wrong missing",
                    int(selected.sum()),
                    int((z == y).sum()),
                    int((selected & (z != y)).sum()),
                    int((selected & missing).sum()),
                )
            if radius == 2 and size == "five":
                print("joint mistakes as truth -> predicted")
                for label in np.unique(y):
                    mask = (joint != "") & (joint != y) & (y == label)
                    if mask.any():
                        print(label, "".join(sorted(joint[mask])))


if __name__ == "__main__":
    check(ink.diagrams())
    check(ink.located())
