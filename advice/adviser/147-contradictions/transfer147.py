"""Train on page 47 only. Use no probe points or proof annotations."""

import json

import numpy as np

from ink147 import trace as t


def threshold(x, y):
    # Constant policies at either end. Use an integer for exact ties.
    vals = np.unique(x)
    cuts = np.r_[-np.inf, (vals[1:] + vals[:-1]) / 2, np.inf]
    pos = y.astype(bool)
    if not pos.any() or pos.all():
        raise ValueError("need bars and plain letters")

    def quality(c):
        return ((x[pos] >= c).sum() * (~pos).sum() + (x[~pos] < c).sum() * pos.sum(), c)

    return max(cuts, key=quality)


def source():
    table = {
        k: v
        for k, v in t.e.lists.locations().items()
        if v[0] == 47 and int(k[3:5]) <= 17
    }
    rows = [
        ((k, s), t.e.point((p, x, y), f, s))
        for k, (p, x, y, f) in table.items()
        for s in (0, 1)
    ]
    bits = t.e.lists.reference(table)
    data = {
        k: (point, int(bit))
        for (k, point), bit in zip(rows, bits, strict=True)
        if k != ("47.13d", 1)
    }
    if len(data) != 31:
        raise ValueError("expected the visible list positions")
    return {k: v[0] for k, v in data.items()}, np.array([v[1] for v in data.values()])


def signals(points, keys):
    train, y = source()
    slots = [(k, s) for k in keys for s in (0, 1)]
    dst = {k: points[k] for k in slots}
    if {p for p, _, _ in dst.values()} != {49, 50, 51}:
        raise ValueError("unexpected test page")
    reader = t.e.reader
    ink = reader.ink132
    records = json.loads((ink.ROOT / "annotations/pages_manifest.json").read_text())
    rec = {v["page"]: v for v in records if v["page"] in (47, 49, 50, 51)}
    if rec[47]["photo"] in {rec[p]["photo"] for p in (49, 50, 51)}:
        raise ValueError("training and test photo overlap")
    lines = [t.kernel(rise, 45, 3) for rise in (-12, -6, 0, 6, 12)]
    values, _, _ = t.measure(train | dst, {}, lines)
    masks = {k: ink.mask(v) for k, v in rec.items()}

    def features(items):
        x = np.array(
            [
                [side, *reader.strokes(masks[p], x, y)]
                for (_, side), (p, x, y) in items.items()
            ]
        )
        extra = np.array([values[k] for k in items])
        return t.design(x, extra), extra

    a, left = features(train)
    b, right = features(dst)
    models = {
        name: np.rint(reader.SCALE * reader.train_predict(a[name], y, b[name]))
        for name in (t.e.BASE, t.e.FULL, t.OPEN)
    }
    logits = t.support(models, right)[t.PLUS]
    cut = threshold(left[:, 1], y)
    print("training", len(y), "bars", int(y.sum()), "cut", round(float(cut), 5))
    strength = right[:, 1].reshape(-1, 2)
    return strength, {
        "strong": strength >= 0.5,
        "calibrated": strength >= cut,
        "transfer": logits.reshape(-1, 2) > 0,
    }


def audit(layout, truth, variants):
    for name, pred in variants.items():
        print(
            name,
            "TP FP FN TN",
            *[
                int(z.sum())
                for z in (truth & pred, ~truth & pred, truth & ~pred, ~truth & ~pred)
            ],
            "both",
            int((truth == pred).all(1).sum()),
        )
        print(
            "opposite signs in +",
            [
                k
                for k, ok in zip(
                    layout.keys, layout.plus & (pred[:, 0] != pred[:, 1]), strict=True
                )
                if ok
            ],
        )
