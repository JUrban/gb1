"""Letter substitutions and site identity in all minimum edit traces for two symbol lists."""

import difflib
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/ms1927"))
import letters as h15
from formulas import dist


def letter(sym):
    return bool(h15.LETTER.fullmatch(sym))


def selected(x, y):
    """Return indices as well as the symbols selected by H15."""
    sites = []
    for op, a, b, c, d in difflib.SequenceMatcher(
        None, x, y, autojunk=False
    ).get_opcodes():
        if op == "replace" and b - a == d - c:
            sites.extend(
                (i, j)
                for i, j in zip(range(a, b), range(c, d), strict=True)
                if letter(x[i]) and letter(y[j])
            )
    if [(x[i], y[j]) for i, j in sites] != list(h15.letter_pairs(x, y)):
        raise ValueError("selector has changed")
    return frozenset(sites)


def paths(x, y):
    """Grid of optimal prefix costs and number of minimisers, with gaps charged at both ends."""
    n, m = len(x), len(y)
    costs = [list(range(m + 1))] + [[i] + [0] * m for i in range(1, n + 1)]
    ways = [[1] * (m + 1)] + [[1] + [0] * m for _ in range(n)]
    for i, a in enumerate(x, 1):
        for j, b in enumerate(y, 1):
            options = (
                costs[i - 1][j] + 1,
                costs[i][j - 1] + 1,
                costs[i - 1][j - 1] + (a != b),
            )
            best = costs[i][j] = min(options)
            count = (ways[i - 1][j], ways[i][j - 1], ways[i - 1][j - 1])
            ways[i][j] = sum(
                k for score, k in zip(options, count, strict=True) if score == best
            )
    return costs, ways


def count_bounds(x, y, costs, pair):
    """Minimum and maximum uses of one directed pair, conditional on first minimising edit cost."""
    prev = [(0, 0)] * (len(y) + 1)
    for i, a in enumerate(x, 1):
        row = [(0, 0)]
        for j, b in enumerate(y, 1):
            best = costs[i][j]
            options = []
            if costs[i - 1][j] + 1 == best:
                options.append(prev[j])
            if costs[i][j - 1] + 1 == best:
                options.append(row[-1])
            if costs[i - 1][j - 1] + (a != b) == best:
                add = int((a, b) == pair)
                lo, hi = prev[j - 1]
                options.append((lo + add, hi + add))
            row.append((min(o[0] for o in options), max(o[1] for o in options)))
        prev = row
    return prev[-1]


@dataclass(frozen=True)
class Alignment:
    cost: int
    paths: int
    forward: frozenset
    reverse: frozenset
    possible: frozenset
    forced: frozenset
    fixed_matches: frozenset
    bounds: dict


def analyse(x, y):
    """Indices i,j refer to individual normalised symbols, zero based."""
    n, m = len(x), len(y)
    d, ways = paths(x, y)
    rev, rways = paths(x[::-1], y[::-1])
    best, k = d[n][m], ways[n][m]
    if best != dist(x, y) or best != rev[n][m] or k != rways[n][m]:
        raise ValueError("distance or path mismatch")
    possible = set()
    forced = set()
    same = set()
    for i, a in enumerate(x):
        if not letter(a):
            continue
        for j, b in enumerate(y):
            if not letter(b) or d[i][j] + (a != b) + rev[n - 1 - i][m - 1 - j] != best:
                continue
            fixed = ways[i][j] * rways[n - 1 - i][m - 1 - j] == k
            if a == b:
                if fixed:
                    same.add((i, j))
                continue
            possible.add((i, j))
            if fixed:
                forced.add((i, j))
    freq = Counter((x[i], y[j]) for i, j in forced)
    bounds = {}
    for pair in sorted({(x[i], y[j]) for i, j in possible}):
        lo, hi = count_bounds(x, y, d, pair)
        if hi < max(lo, 1) or lo < freq[pair]:
            raise ValueError("inconsistent pair bounds")
        bounds[pair] = (lo, hi)
    return Alignment(
        best,
        k,
        selected(x, y),
        frozenset((i, j) for j, i in selected(y, x)),
        frozenset(possible),
        frozenset(forced),
        frozenset(same),
        bounds,
    )
