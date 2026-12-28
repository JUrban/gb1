"""Compare two reported spans and test deliberate substitutions on hand centres."""

import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "99-same-ink"))
import places99 as prev  # noqa: E402

lm = prev.lm
READERS = prev.READERS


def ends(box):
    x, y, u, v = box
    if y != v or u < x:
        raise ValueError("expected an ordered horizontal span")
    return (x, y, x, y), (u, y, u, y)


def near(p, q, scale=1):
    return (
        abs(p[0] - q[0]) <= scale * lm.POINT_DX
        and abs(p[1] - q[1]) <= scale * lm.POINT_DY
    )


def shared(p, q, mask):
    if mask is None:
        return False
    i = lm.ink_at(mask, p)
    return i is not None and i == lm.ink_at(mask, q)


def mutual(a, b):
    """Exploratory. Two horizontal ranges, each containing the other's centre."""
    return (
        a[0] < a[2]
        and b[0] < b[2]
        and abs(a[1] - b[1]) <= lm.POINT_DY
        and 2 * a[0] <= b[0] + b[2] <= 2 * a[2]
        and 2 * b[0] <= a[0] + a[2] <= 2 * b[2]
    )


def compare(a, b, mask):
    if a is None or b is None:
        return Counter(n=1, missing=1)
    x, y = ends(a), ends(b)
    both_points = x[0] == x[1] and y[0] == y[1]
    strict, relaxed = [], []
    for p, q in zip(x, y, strict=True):
        ok = near(p, q)
        strict.append(ok)
        relaxed.append(ok or (not both_points and near(p, q, 2) and shared(p, q, mask)))
    overlap = max(a[0], b[0]) <= min(a[2], b[2])
    current = lm.same_place(a, b, mask)
    return Counter(
        n=1,
        missing=0,
        both_points=int(both_points),
        current=int(current),
        strict=int(all(strict)),
        rescue=int(all(relaxed)),
        one_end=int(sum(strict) == 1),
        midpoint=int(all(strict) or mutual(a, b)),
        range_pair=int(x[0] != x[1] and y[0] != y[1]),
        range_disjoint_x=int(not both_points and not overlap and current),
        current_overlap_inexact=int(current and overlap and not all(strict)),
        ink_only=int(current and not lm.same_place(a, b)),
    )


def span(points):
    if not points or None in points:
        return None
    if any(p[:2] != p[2:] for p in points):
        raise ValueError("expected letter centres")
    y = round(sum(p[1] for p in points) / len(points))
    return points[0][0], y, points[-1][0], y


def windows(line, reader):
    """Require consecutive indexed blanks ordered left to right in both sources."""
    for start in range(len(line) - 1):
        block = []
        for item in line[start : start + 4]:
            n, _, pred, target = item
            if pred[reader] is None:
                break
            if block:
                old, _, last, hand = block[-1]
                if (
                    n != old + 1
                    or last[reader][0] >= pred[reader][0]
                    or hand[0] >= target[0]
                ):
                    break
            block.append(item)
        if len(block) < 2:
            continue
        pair = span([z[2][reader] for z in block[:2]])
        hand = [z[3] for z in block]
        yield "same", pair, span(hand[:2])
        yield "first_only", pair, hand[0]
        if len(hand) >= 3:
            yield "shift_one", pair, span(hand[1:3])
        if len(hand) == 4:
            yield "disjoint", pair, span(hand[2:])


def benchmark():
    rows = prev.sites()
    totals = defaultdict(Counter)
    for page in (122, 123):
        mask = prev.ink(page)
        for _, line, _ in rows[page]:
            for k, reader in enumerate(READERS):
                for test, a, b in windows(line, k):
                    totals[reader + "/" + test].update(compare(a, b, mask))
    return totals
