"""Read each isolated denominator using the other rows, then add the argument."""

import cv2
import numpy as np

import locate157 as l
import table157 as t


def feature(im, box, shift=(0, 0), preserve=False):
    x, y, u, v = box
    dx, dy = shift
    crop = im[y + dy : v + dy, x + dx : u + dx]
    yy, xx = np.nonzero(crop)
    patch = crop[yy.min() : yy.max() + 1, xx.min() : xx.max() + 1].astype(np.float64)
    if preserve:
        pad = []
        for n in patch.shape:
            gap = max(patch.shape) - n
            pad.append((gap // 2, gap - gap // 2))
        patch = np.pad(patch, pad)
    resized = cv2.resize(patch, (32, 32), interpolation=cv2.INTER_AREA)
    g = cv2.GaussianBlur(resized, (0, 0), 1.5).ravel()
    return g / np.linalg.norm(g)


def features(im, shift=(0, 0), preserve=False):
    vec = []
    for i, line in enumerate((t.HERE / "digits.tsv").read_text().splitlines()):
        row, x, y, u, v = map(int, line.split())
        if row != t.LINES[i]:
            raise ValueError("check row order")
        vec.append(feature(im, (x, y, u, v), shift, preserve))
    return np.stack(vec)


def scores(vec, row, reduce, agreed=t.AGREED):
    fits = {}
    for i, r in enumerate(t.LINES):
        if r == row:
            fits[i] = {}
            for d in t.DIGITS:
                source = [k for k, v in agreed.items() if v == d and t.LINES[k] != row]
                fits[i][d] = float(reduce(vec[source] @ vec[i]))
    return fits


def best(fits, solutions):
    """Score only the held row. Give all tied optima."""

    def value(ds):
        return sum(scores[ds[i]] for i, scores in fits.items())

    high = max(map(value, solutions))
    return [ds for ds in solutions if value(ds) >= high - 1e-10]


def votes(fits, solutions):
    digits = tuple(fits)
    unrestricted = tuple(max(fits[i], key=fits[i].get) for i in digits)
    allowed = tuple(max(t.OPTIONS[i], key=fits[i].get) for i in digits)
    winners = best(fits, solutions)
    proof = tuple(
        ds.pop() if len(ds) == 1 else "-"
        for ds in ({s[i] for s in winners} for i in digits)
    )

    def count(seq):
        return sum(t.AGREED.get(i) == d for i, d in zip(digits, seq, strict=True))

    seqs = unrestricted, allowed, proof
    return tuple(map(count, seqs)), seqs, len(winners)


def replay(vec, verbose=False):
    _, solutions = t.search()
    for reduce in (np.max, np.mean):
        totals = np.zeros(3, dtype=int)
        for row in t.ROWS:
            fits = scores(vec, row, reduce)
            subset = [ds for ds in solutions if t.compatible(ds, row)]
            counts, seqs, won = votes(fits, subset)
            totals += counts
            if verbose:
                print(
                    reduce.__name__,
                    row,
                    "".join(t.KEY[i] for i in fits),
                    *("".join(map(str, seq)) for seq in seqs),
                    counts,
                    "choices",
                    len(subset),
                    "ties incl best",
                    won,
                )
                for i, bydigit in fits.items():
                    if i in t.UNCERTAIN or i in (11, 12):
                        print(
                            "  slot",
                            i + 1,
                            {d: round(v, 4) for d, v in bydigit.items()},
                        )
        yield reduce.__name__, tuple(map(int, totals))


if __name__ == "__main__":
    image = l.masks()[40]
    print(dict(replay(features(image), True)))
