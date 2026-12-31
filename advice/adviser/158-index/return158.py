"""Exploratory. Does each next sequent repeat the two indices in reverse?"""

from collections import Counter
from itertools import permutations, product

import numpy as np

import chains158 as c
import read158 as r
from replay158 import display, without_ink

# Zero-based positions. The two singleton pairs already return to the integer 1.
LINKS = (
    (1, 2),
    (0, 3),
    (8, 9),
    (7, 10),
    (13, 14),
    (12, 15),
    (18, 19),
    (17, 20),
    (5, 6),
    (22, 23),
)
RETURNS = ((2, 3), (9, 10), (14, 15), (19, 20))
ENDS = (6, 23)


def paired(factors):
    """Join the factors on the four links crossing between them."""
    (left, small), (right, large) = factors
    columns = dict(zip(right, large.T, strict=True))
    keep = np.ones(len(large), dtype=bool)
    for i, j in LINKS:
        if i in columns:
            keep &= columns[i] == columns[j]
    candidates = large[keep]
    out = []
    for row in small:
        given = dict(zip(left, row, strict=True))
        match = np.ones(len(candidates), dtype=bool)
        for i, j in LINKS:
            if i in given:
                match &= candidates[:, list(right).index(j)] == given[i]
        combined = np.zeros((match.sum(), 24), dtype=np.uint8)
        combined[:, left] = row
        combined[:, right] = candidates[match]
        out.append(combined)
    return np.vstack(out)


def reassign():
    """Permuting the return sequents preserves the full proof constraints."""
    for order, ends in product(permutations(RETURNS), permutations(ENDS)):
        idx = np.arange(24)
        for pair, replacement in zip(RETURNS, order, strict=True):
            idx[list(pair)] = replacement
        idx[list(ENDS)] = ends
        yield idx


def copy_only(scores):
    x = scores.argmax(axis=1)
    for i, j in LINKS:
        x[i] = x[j] = (scores[i] + scores[j]).argmax()
    return x


def choose(pool, scores):
    sums = r.total(np.arange(24), pool, scores)
    if np.count_nonzero(sums > sums.max() - 1e-10) != 1:
        raise ValueError("tie")
    return pool[sums.argmax()]


def report(images):
    key = r.reference()
    raw = c.factors()
    pair = paired(raw)
    style = paired(tuple(map(c.conventional, raw)))
    for pool in (pair, style):
        without_ink([(np.arange(24), pool)], key)
    # Ink-free diagnostic. After the two style restrictions and pairing,
    # try listing the four subdivisions on 06 and 07 in left-to-right order.
    ordered = style[(style[:, 11] < style[:, 16]) & (style[:, 16] < style[:, 21])]
    print("ordered 06 and 07", len(ordered), [display(x) for x in ordered])
    assert np.array_equal(ordered, key[None, :])
    for preserve in (False, True):
        print("preserve", preserve)
        results = []
        ranks = []
        chosen = []
        for rows, scores in r.galleries(images, preserve):
            readings = [copy_only(scores), choose(style, scores)]
            readings.extend(choose(pair[:, idx], scores) for idx in reassign())
            # Choose a pairing by visual evidence alone within the proof-valid set.
            options = np.stack(readings[2:])
            evidence = r.total(np.arange(24), options, scores)
            if np.count_nonzero(evidence > evidence.max() - 1e-10) != 1:
                raise ValueError("tied pairings")
            ranks.append(int(1 + (evidence > evidence[0]).sum()))
            chosen.append(options[evidence.argmax()])
            if rows == r.PRIMARY:
                print("copy, style + pairs, pairs", *map(display, readings[:3]))
            results.append(readings)
        array = np.array(results)
        hits = (array[:, :, r.CLEAR] == key[list(r.CLEAR)]).sum(axis=2)
        for j, name in enumerate(["copy", "style + pairs", "pairs"]):
            print(
                name,
                hits[0, j],
                "sum",
                hits[:, j].sum(),
                "mean",
                round(float(hits[:, j].mean()), 4),
                "exact",
                sum(hits[:, j] == 22),
                Counter(display(x) for x in array[:, j, r.t.UNCERTAIN]),
            )
        selected = np.stack(chosen)
        adaptive = (selected[:, r.CLEAR] == key[list(r.CLEAR)]).sum(axis=1)
        print(
            "rank of adjacent returns",
            ranks[0],
            Counter(ranks),
            "free choice",
            adaptive[0],
            adaptive.mean(),
            sum(adaptive == 22),
            Counter(display(x) for x in selected[:, r.t.UNCERTAIN]),
        )
        alt = hits[:, 3:].mean(axis=0)
        print(
            "47 shuffled means min/mean/max",
            alt.min(),
            alt.mean(),
            alt.max(),
            "as good as real",
            sum(alt >= hits[:, 2].mean()),
        )


if __name__ == "__main__":
    report(r.d.l.masks())
