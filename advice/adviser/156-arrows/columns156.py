"""Exploratory column and repeated-ink controls after viewing transfer errors."""

import numpy as np

import arrows156 as a
import read156 as reader


def remove_dividers(image):
    out = image.copy()
    for g in a.ink.pieces(image):
        h = int(np.ptp(g[1])) + 1
        if h > 220 and h > a.ink.span(g):
            out[g[1], g[0]] = 0
    return out


def exclusive(hits):
    """Truncate before a final letter found in the preceding column."""
    # Components are sets of actual pixels, not intersecting bounding boxes.
    taken = {
        (int(x), int(y)) for _, right in hits.values() for g in right for x, y in g.T
    }
    out = {}
    for z, (left, right) in hits.items():
        start = 0
        for i in range(len(left) - 1, -1, -1):
            if any((int(x), int(y)) in taken for x, y in left[i].T):
                start = i + 1
                break
        out[z] = (left[start:], right)
    return out


def compare(images, arrows):
    for guard in (False, True):
        base = {
            p: a.associate(remove_dividers(im) if guard else im, arrows[p])
            for p, im in images.items()
        }
        for stop in (False, True):
            hits = {p: exclusive(forms) if stop else forms for p, forms in base.items()}
            stats, n = reader.assess(hits)
            score = reader.dev.score(
                {p: images[p] for p in a.DEV}, {p: hits[p] for p in a.DEV}
            )
            yield guard, stop, stats, n, score


def margin(images, arrows):
    """Check the bottom-edge miss. Add one maximum template height to each search."""
    hits = {}
    for p, image in images.items():
        if p in a.NEXT:
            padded = np.pad(image, ((0, 72), (0, 0)))
            peaks = a.search(padded, images[31])
        else:
            peaks = arrows[p]
        # Only the detector sees the extra blank space.
        hits[p] = exclusive(a.associate(remove_dividers(image), peaks))
    for p in a.NEXT:
        matched = reader.test.pair(reader.test.labels(p), list(hits[p]))
        extras = [
            (z.x, z.y)
            for z, (left, right) in hits[p].items()
            if z not in matched.values() and left and right
        ]
        print(
            "padded",
            p,
            "peaks",
            len(hits[p]),
            "matched",
            len(matched),
            "extra with letters",
            extras,
        )
    return reader.assess(hits)


if __name__ == "__main__":
    images = a.masks((*a.DEV, *a.NEXT))
    arrows = {p: a.search(im, images[31]) for p, im in images.items()}
    for guard, stop, stats, n, score in compare(images, arrows):
        print("divider", guard, "exclusive", stop, "references", n)
        print("development", dict(score))
        for k, v in stats.items():
            print(k, v)
    print("bottom margin with both checks")
    stats, n = margin(images, arrows)
    for k, v in stats.items():
        print(k, v)
