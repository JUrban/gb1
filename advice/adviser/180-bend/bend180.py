"""Hide opposite ends of each 2, then localize intact similarities. See plan.md."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "179-faint"))
import faint179 as f

c = f.c
MODES = ("intact", "top", "bottom", "top-ink", "bottom-ink")


def quarter(n):
    return (n + 2) // 4


def blank(mask, *, bottom, by_ink, reverse=False):
    """Keep the tight frame, even when its edge rows become completely blank."""
    result = mask.copy()
    view = result[::-1] if bottom else result
    if by_ink:
        if reverse:
            view = view[:, ::-1]
        y, x = np.nonzero(view)
        k = quarter(len(y))
        view[y[:k], x[:k]] = 0
    else:
        view[: quarter(len(mask))] = 0
    return result


def references(pool):
    refs, digits = pool.banks[1]
    names = list(f.names_boxes())
    return dict(zip(names, [refs[i] for i in np.flatnonzero(digits == 2)], strict=True))


def compare(text, photos, pool, refs):
    """Each example gets seven views. Average the two partial-row orders."""
    masks = []
    for mask in refs.values():
        masks.append(mask)
        for bottom in (False, True):
            masks.append(blank(mask, bottom=bottom, by_ink=False))
        for bottom in (False, True):
            for reverse in (False, True):
                masks.append(blank(mask, bottom=bottom, by_ink=True, reverse=reverse))
    center, shifted = f.rates(text, photos, pool, masks)
    x = np.stack([center, shifted], axis=1).reshape(len(refs), 7, 2, 7)
    return np.concatenate(
        [x[:, :3], x[:, 3:].reshape(len(refs), 2, 2, 2, 7).mean(2)], axis=1
    )


def parts(mask, keep):
    """Group normalized coordinates by cell row. Overlapping cells occur twice."""
    desc = c.t.s.r.descriptor(mask, keep).reshape(3, 3, 2, 2, 9)
    upper = np.arange(3)[:, None] + np.arange(2)[None, :] < 2
    return desc.transpose(0, 2, 1, 3, 4)[upper].ravel(), desc.transpose(0, 2, 1, 3, 4)[
        ~upper
    ].ravel()


def intact(text, refs, keep):
    """Query × reference × grid half. The last axis sums to ordinary similarity."""
    queries = [
        text.samples[i * c.N + f.m.CENTER] for i in f.m.groups(text.marks)["list"]
    ]
    q = np.array([parts(x, keep) for x in queries])
    r = np.array([parts(x, keep) for x in refs.values()])
    return np.einsum("qhd,rhd->qrh", q, r)


def report(text, refs, scores):
    print(
        "list right wrong skip false4 | true4 right wrong skip, center and shift mean (%)"
    )
    for (name, mask), table in zip(refs.items(), scores, strict=True):
        k = quarter(len(mask))
        print(
            name,
            "height, ink, ink above/below, matched",
            len(mask),
            np.count_nonzero(mask),
            np.count_nonzero(mask[:k]),
            np.count_nonzero(mask[-k:]),
            quarter(np.count_nonzero(mask)),
        )
        for label, (center, shifted) in zip(MODES, table, strict=True):
            print(label, center.round(3), shifted.round(3))
    print("intact similarity, averaged over list marks")
    for keep in (False, True):
        values = intact(text, refs, keep)
        print("padded" if keep else "square", "upper lower total")
        for name, pair in zip(refs, values.mean(0), strict=True):
            print(name, *np.round([*pair, pair.sum()], 5))
        b = values[:, list(refs).index("40.03b")]
        for name in ("40.03a", "p5"):
            d = values[:, list(refs).index(name)] - b
            print(
                name,
                "minus 40.03b",
                d.mean(0).round(5),
                "upper larger",
                int((d[:, 0] > d[:, 1]).sum()),
                "of",
                len(d),
            )


if __name__ == "__main__":
    _, text, photos, pool = c.inputs()
    refs = references(pool)
    report(text, refs, compare(text, photos, pool, refs))
