"""Exploratory check. Could a fixed 2 already on hand do as well?"""

import numpy as np

import list178 as m

c = m.c


def sources(train, photos, pool):
    yield "ending", pool.endings[2], None
    for name, (refs, labels) in zip(["35", "denominator"], pool.banks, strict=True):
        yield name, [refs[i] for i in np.flatnonzero(labels == 2)], None
    yield "subscript", *m.controls(train, photos)


def fixed(text, photos, pool, twos):
    """One fixed 2 per column. Keep 177's 4 and both sources of 8."""
    x = m.direct(text, pool, pool.names.index("40.p2"), twos)[:, :, m.CENTER].mean(
        axis=0
    )
    rows = []
    for page in m.LIST:
        keep = [i for i, r in enumerate(text.marks) if photos[r.page] != photos[page]]
        g = m.groups([text.marks[i] for i in keep])
        left = x[keep][g["list"]].mean(axis=0)
        right = x[keep][g["four"]].mean(axis=0)
        rows.append(np.column_stack([left[:, 0], left[:, 3], right[:, 0]]))
    return np.stack(rows)


def report(train, text, photos, pool):
    print(
        "Existing source, n, list right / false 4 / four right %, best list by hindsight"
    )
    for name, twos, w in sources(train, photos, pool):
        scores = 100 * fixed(text, photos, pool, twos).mean(axis=0)
        if name == "denominator":
            labels = [
                f"{r.page}.{r.name}" if r.name.startswith("p") else r.name
                for r in c.a.inventory()
                if r.page in (39, 40) and r.digit == 2
            ]
            for label, v in zip(labels, scores, strict=True):
                print(label, v.round(3))
        print(
            name,
            len(twos),
            np.average(scores, axis=0, weights=w).round(3),
            scores[scores[:, 0].argmax()].round(3),
        )


if __name__ == "__main__":
    report(*c.inputs())
