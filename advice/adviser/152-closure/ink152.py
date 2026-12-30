"""Same matcher as 151. Only its two source and instruction rows per page are examples."""

import sys

import numpy as np

from select152 import HERE, f, manifest, material

sys.path.insert(0, str(HERE.parent / "151-instructions"))
import ink151 as prev

ABC = "xyz"
SHIFTS = (0, -8, 8)


def targets(cases):
    if manifest(cases) != (HERE / "masked.tsv").read_text():
        raise ValueError("masked forms changed")
    records = (HERE / "points.tsv").read_text().splitlines()
    expected = [(c, i) for c in cases for i in range(1, c.n + 1)]
    sites = []
    for (case, i), line in zip(expected, records, strict=True):
        addr, j, x, y = line.split()
        if (addr, int(j)) != (case.addr, i):
            raise ValueError("location mismatch")
        site = prev.p.r.Site(case.photo, case.page, case.row, int(x), int(y))
        if i > 1 and sites[-1].x >= site.x:
            raise ValueError("position order")
        sites.append(site)
    return sites


def examples():
    lines = f.rows([62, 94])
    photos = f.pages()
    sites = []
    names = []
    pts = [
        tuple(map(int, line.split()))
        for line in (prev.HERE / "points.tsv").read_text().splitlines()
    ]
    for page, row in [(62, 9), (62, 10), (94, 20), (94, 21)]:
        letters = "".join(
            f.mask(raw)[1] for raw in lines[page, row][1].split("$")[1::2]
        )
        chosen = [
            prev.p.r.Site(photos[p], p, r, x, y)
            for p, r, x, y in pts
            if (p, r) == (page, row)
        ]
        if len(letters) != len(chosen):
            raise ValueError("gallery changed")
        sites.extend(chosen)
        names.extend(letters)
    if set(names) != set(ABC):
        raise ValueError("unexpected alphabet")
    return sites, np.array(names)


def scores(cases):
    base = targets(cases)
    gallery, names = examples()
    if {s.photo for s in base} & {s.photo for s in gallery}:
        raise ValueError("photographs overlap")
    ink = prev.p.ink
    masks = ink.p.placement.masks(base + gallery)
    xs = np.array([s.x // 2 for s in gallery])
    views = np.concatenate(
        [ink.p.patches(gallery, masks, xs + i) for i in range(-2, 3)]
    )
    all_scores = []
    for dx in SHIFTS:
        patches = ink.p.patches(base, masks, np.array([(s.x + dx) // 2 for s in base]))
        sims = sum(ink.scores(patches, views, view) for view in ("full", "centre"))
        sims = sims.reshape(len(base), 5, len(gallery)).mean(1) / 2
        sims /= ink.c.r.optical.reader.SCALE
        all_scores.append(
            np.stack([sims[:, names == name].mean(1) for name in ABC], axis=-1)
        )
    return np.array(all_scores)


if __name__ == "__main__":
    print(scores(material()[0]).shape)
