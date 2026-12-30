"""Detect first. Link to the known development figures only after locating ink."""

import json
import sys
from collections import Counter

import arrows156 as a

sys.path.insert(0, str(a.HERE.parent / "153-contrast"))
import joint155 as j
import terms153 as t

h = j.r.h
SKIP = {(33, 6), (33, 19), (33, 20), (34, 11)}


def tasks():
    layout, occupied, key = h.material()
    for b in h.blocks(layout, occupied):
        if b.address == "33.06":
            continue
        rows = tuple(i for i in b.upper if (b.page, i) not in SKIP)
        yield (
            b,
            rows,
            key[b.page, b.lower],
            key[b.page, b.result],
            [key[b.page, i] for i in rows],
        )


def link(hits, x, y, u, v):
    """Prefer the right member of a near tie in a wide row."""
    pool = [b for b in hits if x <= b.x < u and y <= b.y < v]
    if not pool:
        return [], []
    top = max(b.score for b in pool)
    best = max((b for b in pool if b.score >= top - 0.08), key=lambda b: b.x)
    return hits[best]


def by_row(hits):
    boxes = json.loads((h.f.ROOT / "annotations/row_boxes.json").read_text())["pages"]
    return {
        (p, n): link(scores, *bounds)
        for p, scores in hits.items()
        for n, bounds in enumerate(boxes[f"{p:03}"]["rows"])
    }


def prepare(images, hits):
    found = by_row(hits)
    pages = h.f.pages()
    sites = []
    matched = []
    # The labels of the contributing rows are kept out of the detector.
    for b, rows, major, result, gold in tasks():
        p = b.page
        left = [found[p, i][0] for i in rows]
        right = [found[p, i][1] for i in rows]
        lower = a.ink.divide(found[p, b.lower][0], len(major) - 1)
        conclusion = a.ink.divide(found[p, b.result][0], len(result) - 1)
        if not lower or not conclusion or not all(left) or not all(right):
            yield (b.address, gold, None, None, None)
            continue
        refs = {c: a.ink.shape(g) for c, g in zip(result[:-1], conclusion, strict=True)}
        centers = [a.point(g[0]) for g in right] + [a.point(g) for g in lower]
        start = len(sites)
        sites.extend(t.p.r.Site(pages[p], p, -1, x, y) for x, y in centers)
        matched.append((b.address, p, major, refs, left, centers, start, gold))
    if not sites:
        return
    # Reuse the original resolution masks, as in place144.masks.
    masks = {}
    for p, image in images.items():
        ny, nx = (v // 2 for v in image.shape)
        masks[p] = image[: 2 * ny, : 2 * nx].reshape(ny, 2, nx, 2).max((1, 3)) > 0
    sim = t.similarity(sites, masks)
    for addr, p, major, refs, left, centers, start, gold in matched:
        k = len(left)
        windows = [a.ink.window(images[p], pt) for pt in centers]
        plain = None
        if all(w is not None for w in windows):
            ends = [
                {c: float(q @ v) for c, v in zip(major[:-1], windows[k:], strict=True)}
                for q in windows[:k]
            ]
            plain = j.recognize(major, refs, left, ends)[1]
        scores = sim[start : start + k, start + k : start + len(centers)]
        ends = [dict(zip(major[:-1], row, strict=True)) for row in scores]
        independent, distinct = j.recognize(major, refs, left, ends)
        yield addr, gold, plain, independent, distinct


def score(images, hits, verbose=False):
    counts = Counter()
    for addr, gold, plain, independent, distinct in sorted(prepare(images, hits)):
        counts["lines"] += len(gold)
        counts["blocks"] += 1
        if verbose:
            print(addr, gold, plain, independent, distinct)
        for name, guesses in (
            ("center", plain),
            ("independent", independent),
            ("distinct", distinct),
        ):
            if guesses is None:
                counts[name + "_miss"] += len(gold)
                continue
            counts[name] += sum(x == y for x, y in zip(guesses, gold, strict=True))
            counts[name + "_block"] += int(guesses == gold)
    return counts


def run(images):
    arrows = {p: a.search(im, images[31]) for p, im in images.items()}
    for detach in (False, True):
        hits = {p: a.associate(im, arrows[p], detach) for p, im in images.items()}
        counts = score(images, hits, True)
        print("detach", detach, dict(counts))


if __name__ == "__main__":
    run(a.masks(a.DEV))
