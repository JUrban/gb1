"""Exploratory checks after the primary comparison, as noted in plan.md."""

import numpy as np

from score153 import lists, optimum
from terms153 import (
    HERE,
    MAIN,
    PARTNER,
    ROWS,
    SHIFTS,
    f,
    matrices,
    p,
    similarity,
    sites,
)


def directions(s, indices):
    # Remove the result and see what first-operand matching alone predicts.
    for page in MAIN:
        forward = []
        copied = []
        reversed_pair = []
        for i, n in enumerate(ROWS[page]):
            t, _ = lists(s, indices, hide=(page, n))
            forward.append(t[page][i, :, 0].argmax() + 1)
            if page in PARTNER:
                partner = t[PARTNER[page]].max(2)
                copied.append(partner[i].argmax() + 1)
                reversed_pair.append(optimum(t[page].max(2) + partner[::-1])[0][i] + 1)
        yield (
            page,
            tuple(map(int, forward)),
            tuple(map(int, copied)),
            tuple(map(int, reversed_pair)),
        )


def template_scores(dx):
    points, indices = sites()
    data = []
    for row in (HERE / "template.tsv").read_text().splitlines():
        n, *coords = map(int, row.split())
        if n not in (18, 20) or len(coords) != 8:
            raise ValueError("bad template")
        data.extend(
            p.r.Site(f.pages()[57], 57, n, x + (dx if i else 0), y)
            for i, (x, y) in enumerate(zip(coords[::2], coords[1::2], strict=True))
        )
    for n in ROWS[57]:
        data.extend(points[j] for j in indices[57, n][2:5])
    # Only the two templates and two premises are present.
    s = similarity(data)
    for swap in [False, True]:
        for i, n in enumerate(ROWS[57]):
            start = 4 * ((1 - i) if swap else i)
            args = np.arange(start + 1, start + 4)
            premise = np.arange(8 + 3 * i, 11 + 3 * i)
            formal = s[start, args]
            shared = s[args, premise]
            yield swap, n, formal, formal + shared.sum() - shared


def report(batches):
    for dx, s, indices in batches:
        print(dx, "hidden result: page, forward, direct copy, reversed pairing")
        for row in directions(s, indices):
            print(*row)
    for dx in SHIFTS:
        for swap, n, formal, combined in template_scores(dx):
            print(
                dx,
                swap,
                n,
                formal.argmax() + 1,
                combined.argmax() + 1,
                formal.round(4),
                combined.round(4),
            )


if __name__ == "__main__":
    report(matrices())
