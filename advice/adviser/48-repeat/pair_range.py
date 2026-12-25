"""Bounds on exact agreements over optimal monotone formula alignments."""
from argparse import ArgumentParser
from dataclasses import dataclass
from fractions import Fraction
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts/ms1927"))
import formula_check as F

SIDES = ("left", "right", "pooled")
GROUPS = ("all", "agreed", "doubtful", "unknown")
KEYS = tuple((side, group) for side in SIDES for group in GROUPS)
ZERO = (0,)*len(KEYS)


@dataclass(frozen=True)
class Item:
    symbols: tuple
    same: bool | None

    def __post_init__(self):
        if not (isinstance(self.symbols, tuple) and self.symbols and
                all(isinstance(s, str) and s for s in self.symbols)):
            raise ValueError("Expected normalized, nonempty symbol sequences")
        if self.same is not None and type(self.same) is not bool:
            raise ValueError("Use a Boolean or null for second-reader status")


def weights(left, right):
    def take(item, group):
        if item is None or len(item.symbols) < 4:
            return 0
        label = "unknown" if item.same is None else "agreed" if item.same else "doubtful"
        return int(group in ("all", label))
    return tuple((take(left, g) if s != "right" else 0)+(take(right, g) if s != "left" else 0)
                 for s, g in KEYS)


def distance(a, b):
    return Fraction(F.dist(a.symbols, b.symbols), max(len(a.symbols), len(b.symbols)))


@dataclass(frozen=True)
class Cell:
    cost: Fraction
    paths: int
    low: tuple
    high: tuple


def plus(a, b):
    return tuple(i+j for i, j in zip(a, b, strict=True))


def solve(left, right):
    """Only cost is optimized. Score extrema are taken separately on the optimal edges."""
    previous = [Cell(Fraction(j), 1, ZERO, ZERO) for j in range(len(right)+1)]
    for i, a in enumerate(left, 1):
        row = [Cell(Fraction(i), 1, ZERO, ZERO)]
        for j, b in enumerate(right, 1):
            d = distance(a, b)
            links = [(previous[j], 1, ZERO), (row[-1], 1, ZERO),
                     (previous[j-1], d, ZERO if d else weights(a, b))]
            best = min(c.cost+step for c, step, _ in links)
            keep = [(c, gain) for c, step, gain in links if c.cost+step == best]
            low = tuple(map(min, zip(*(plus(c.low, w) for c, w in keep))))
            high = tuple(map(max, zip(*(plus(c.high, w) for c, w in keep))))
            row.append(Cell(best, sum(c.paths for c, _ in keep), low, high))
        previous = row
    return previous[-1]


def actual(left, right):
    """Use the project's tie direction. Check the returned cost exactly."""
    def rows(items):
        return [(i, f.symbols) for i, f in enumerate(items)]
    total, same = Fraction(), ZERO
    for i, j in F.pair(rows(left), rows(right)):
        if i is None or j is None:
            total += 1
        else:
            d = distance(left[i], right[j])
            total += d
            if not d:
                same = plus(same, weights(left[i], right[j]))
    return total, same


def report(left, right):
    result = solve(left, right)
    c, original = actual(left, right)
    r, rev = actual(left[::-1], right[::-1])
    if not c == r == result.cost:
        raise ValueError("Floating and rational costs disagree, inspect the optimum separately")
    denom = ZERO
    for a in left:
        denom = plus(denom, weights(a, None))
    for b in right:
        denom = plus(denom, weights(None, b))
    cells = {s: {} for s in SIDES}
    for k, (side, group) in enumerate(KEYS):
        if not all(0 <= result.low[k] <= v <= result.high[k] <= denom[k] for v in (original[k], rev[k])):
            raise ValueError("Score outside the optimal range")
        cells[side][group] = dict(n=denom[k], low=result.low[k], high=result.high[k],
                                  original=original[k], reverse=rev[k])
    return dict(cost=str(result.cost), paths=result.paths, counts=cells)


def read(path):
    data = json.loads(path.read_bytes())
    if not isinstance(data, list) or not all(isinstance(v, dict) and set(v) == {"symbols", "same"}
                                             and type(v["symbols"]) is list for v in data):
        raise ValueError("Expected ordered symbol and flag records only")
    return [Item(tuple(v["symbols"]), v["same"]) for v in data]


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("left", type=Path)
    p.add_argument("right", type=Path)
    args = p.parse_args()
    print(json.dumps(report(read(args.left), read(args.right)), indent=2))
