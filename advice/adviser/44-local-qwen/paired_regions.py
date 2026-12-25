"""Match proposal IDs and region IDs without consulting any text."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations


def require(ok, message):
    if not ok:
        raise ValueError(message)


@dataclass(frozen=True)
class Region:
    number: int
    rows: tuple[int, ...]
    box: tuple[int, int, int, int] | None = None


@dataclass(frozen=True)
class Group:
    rows: tuple[int, ...]
    regions: tuple[int, ...]

    @property
    def kind(self):
        if not self.rows:
            return "supplemental"
        if len(self.rows) == 1:
            return "single" if len(self.regions) == 1 else "split"
        return "merged" if len(self.regions) == 1 else "many"


def link(rows, regions):
    """Return each component once, in physical order followed by supplemental records."""
    rows, regions = list(rows), list(regions)
    require((rows or regions) and all(type(i) is int and i >= 0 for i in rows)
            and rows == sorted(set(rows)), "invalid proposal IDs or order")
    by_row = defaultdict(list)
    by_region = {}
    supplemental = []
    for i, region in enumerate(regions, 1):
        require(type(region.number) is int and region.number == i, "region order or numbering")
        require(all(type(k) is int and k in rows for k in region.rows)
                and len(set(region.rows)) == len(region.rows), "invalid reference to a proposal")
        if region.box is not None:
            b = region.box
            require(len(b) == 4 and all(type(x) is int for x in b)
                    and 0 <= b[0] < b[2] and 0 <= b[1] < b[3], "bad box")
        if not region.rows:
            require(region.box is not None, "supplemental record needs a box")
            supplemental.append(Group((), (i,)))
        for k in region.rows:
            by_row[k].append(i)
        by_region[i] = region.rows
    require(set(by_row) == set(rows), "unaccounted proposal")
    groups, visited = [], set()
    for k in rows:
        if k in visited:
            continue
        pending, physical, linked = [k], set(), set()
        while pending:
            j = pending.pop()
            if j in physical:
                continue
            physical.add(j)
            for i in by_row[j]:
                if i not in linked:
                    linked.add(i)
                    pending.extend(by_region[i])
        groups.append(Group(tuple(sorted(physical)), tuple(sorted(linked))))
        visited.update(physical)
    result = groups + supplemental
    require(sorted(k for g in result for k in g.rows) == rows and
            sorted(i for g in result for i in g.regions) == list(by_region), "component partition")
    return result


def compare_span(a, b):
    """-1 if a precedes b, +1 if b precedes a, 0 if interleaved."""
    return -1 if a[-1] < b[0] else 1 if b[-1] < a[0] else 0


def layout(groups):
    counts = Counter()
    for g in groups:
        counts.update(groups=1, rows=len(g.rows), regions=len(g.regions))
        counts[g.kind] += 1
        counts[g.kind+"_rows"] += len(g.rows)
    for a, b in combinations((g for g in groups if g.rows), 2):
        x, y = compare_span(a.rows, b.rows), compare_span(a.regions, b.regions)
        counts.update(pairs=1, physical_interleaving=int(not x), reading_interleaving=int(not y),
                      both_interleaved=int(not (x or y)), comparable=int(bool(x and y)),
                      inversions=int(x*y < 0))
    require(counts["pairs"] == counts["comparable"] + counts["physical_interleaving"]
            + counts["reading_interleaving"] - counts["both_interleaved"], "pair partition")
    return counts
