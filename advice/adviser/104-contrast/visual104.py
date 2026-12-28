"""Does the writing on either side of a given letter predict round parentheses?"""

import json
import re
from collections import Counter
from itertools import product
from typing import NamedTuple

import cv2
import numpy as np

import edges104 as e
from point104 import h, inventory

OFFSETS = tuple(product((-10, 0, 10), repeat=2))


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def features(gray, x, y):
    """160 x 120 samples in two disjoint sets of cells. One extra pixel for Sobel."""
    if not (0 <= x < gray.shape[1] and 0 <= y < gray.shape[0]):
        raise ValueError("location outside photo")
    xx = np.clip(np.arange(x - 81, x + 81), 0, gray.shape[1] - 1)
    yy = np.clip(np.arange(y - 61, y + 61), 0, gray.shape[0] - 1)
    crop = gray[np.ix_(yy, xx)]
    dx, dy = (cv2.Sobel(crop, cv2.CV_64F, i, 1 - i)[1:-1, 1:-1] for i in (1, 0))
    bins = np.floor(np.arctan2(dy, dx) * 9 / np.pi).astype(int) % 9
    row, col = np.indices(bins.shape)
    cell = (row // 10) * 16 + col // 10
    hist = np.bincount(
        (cell * 9 + bins).ravel(),
        weights=np.hypot(dx, dy).ravel(),
        minlength=12 * 16 * 9,
    )
    cells = unit(hist.reshape(12, 16, 9))
    centre = (np.arange(16) >= 6) & (np.arange(16) < 10)
    return dict(
        sides=unit(cells[:, ~centre].ravel()), centre=unit(cells[:, centre].ravel())
    )


class Sample(NamedTuple):
    photo: str
    page: int
    row: int
    symbol: str
    flanks: int


def develop():
    data, vectors, shifts = [], [], []
    last = None
    for row, (page, line, slots) in enumerate(inventory()):
        if page != last:
            meta = h.prev.PAGES[page]
            gray = cv2.cvtColor(h.prev.camera(page), cv2.COLOR_RGB2GRAY)
            last = page
        for n, symbol, _, target in line:
            _, math, left, right = slots[n]
            if math % 2 and re.fullmatch("[A-Za-z]", symbol):
                data.append(Sample(meta["photo"], page, row, symbol, left + right))
                x, y = target[:2]
                grid = [features(gray, x + dx, y + dy) for dx, dy in OFFSETS]
                vectors.append(grid[OFFSETS.index((0, 0))])
                shifts.append(np.stack([f["sides"] for f in grid]))
    return (
        data,
        {k: np.stack([f[k] for f in vectors]) for k in ("sides", "centre")},
        np.stack(shifts),
    )


def vote(scores, data, query=None, same_letter=False):
    """The class with larger mean similarity wins. None if a class is unavailable."""
    groups = ([], [])
    for s, r in zip(scores, data, strict=True):
        if query and (
            query.photo == r.photo or (same_letter and query.symbol != r.symbol)
        ):
            continue
        groups[r.flanks == 2].append(s)
    if not all(groups):
        return None
    delta = np.mean(groups[1]) - np.mean(groups[0])
    return 0.5 if abs(delta) < 1e-10 else int(delta > 0)


def evaluate(data, predictions):
    c = Counter()
    for r, v in zip(data, predictions, strict=True):
        cls = ("none", "one", "both")[r.flanks]
        if v is None:
            c[cls + "_skipped"] += 1
        else:
            c[cls + "_n"] += 1
            c[cls + "_votes"] += v
            c["ties"] += int(v == 0.5)
    neg = c["none_n"] + c["one_n"]
    if neg and c["both_n"]:
        c["balanced_accuracy"] = round(
            (
                1
                - (c["none_votes"] + c["one_votes"]) / neg
                + c["both_votes"] / c["both_n"]
            )
            / 2,
            4,
        )
    return dict(c)


def support(data):
    return dict(
        n=len(data),
        photos=len({r.photo for r in data}),
        pages=len({r.page for r in data}),
        rows=len({r.row for r in data}),
        letters=len({r.symbol for r in data}),
    )


def validate(data, features_by_region):
    report = {}
    for k, matrix in features_by_region.items():
        kernel = matrix @ matrix.T
        free = [
            vote(scores, data, row) for scores, row in zip(kernel, data, strict=True)
        ]
        for same in (False, True):
            votes = (
                [
                    vote(scores, data, row, True)
                    for scores, row in zip(kernel, data, strict=True)
                ]
                if same
                else free
            )
            name = k + ("/same_letter" if same else "")
            report[name] = {"all": evaluate(data, votes)}
            if same:
                report[name]["unrestricted_on_same_subset"] = evaluate(
                    data,
                    [
                        v if w is not None else None
                        for v, w in zip(free, votes, strict=True)
                    ],
                )
            for group, hand in (("hand", True), ("agreement", False)):
                selected = [
                    i for i, r in enumerate(data) if (r.page in (122, 123)) == hand
                ]
                report[name][group] = evaluate(
                    [data[i] for i in selected], [votes[i] for i in selected]
                )
    return report


def stability(data, sides, shifts):
    """Exploratory control for interpretation of the two new grids."""
    out = {c: Counter() for c in ("none", "one", "both")}
    for query, shifted in zip(data, shifts, strict=True):
        votes = [vote(scores, data, query) for scores in shifted @ sides.T]
        if None in votes:
            raise ValueError("missing support")
        name = ("none", "one", "both")[query.flanks]
        k = "never" if max(votes) == 0 else "always" if min(votes) == 1 else "mixed"
        out[name][k] += 1
        out[name]["centre_yes"] += int(votes[OFFSETS.index((0, 0))] == 1)
    return out


def probe(data, matrices):
    real, _ = e.candidates()
    affected, side = e.displaced(real)
    pairs = {name for name, (x, y) in real.items() if e.terminal_pair(x, y)}
    if len(pairs) != 2 or affected not in pairs or side != 1:
        raise ValueError("unexpected contrast")
    results = {}
    for row, _, boxes in h.packet_rows():
        if row["name"] not in pairs:
            continue
        panel = "displaced" if row["name"] == affected else "other"
        gray = cv2.cvtColor(h.wide(row["photo side"]), cv2.COLOR_RGB2GRAY)
        for reader, (x0, y0, x, y) in zip(h.READERS, boxes, strict=True):
            if x <= x0 or y0 != y:
                raise ValueError("expected a range")
            grid = [features(gray, x + dx, y + dy) for dx, dy in OFFSETS]
            for region, m in matrices.items():
                votes = [vote(m @ f[region], data) for f in grid]
                if None in votes:
                    raise ValueError("one class absent")
                results[f"{panel}/{reader}/{region}"] = dict(
                    at_point=votes[OFFSETS.index((0, 0))],
                    votes=sum(votes),
                    ties=votes.count(0.5),
                    n=len(votes),
                )
    if len(results) != 8:
        raise ValueError("incomplete grid")
    return results


def audit():
    cv2.setNumThreads(1)
    data, matrices, shifts = develop()
    counts = {
        k: support([r for r in data if r.flanks == n])
        for n, k in enumerate(("none", "one", "both"))
    }
    return dict(
        total=support(data),
        classes=counts,
        held_photo=validate(data, matrices),
        held_photo_grid=stability(data, matrices["sides"], shifts),
        grid=probe(data, matrices),
    )


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
