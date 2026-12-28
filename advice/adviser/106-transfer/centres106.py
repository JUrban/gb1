"""Load fixed letter centres, keeping the address in the original edit."""

from collections import defaultdict
from typing import NamedTuple

from pool106 import HERE, Mark, photo, sample


class Centre(NamedTuple):
    page: str
    row: int
    letter: str
    mark: Mark
    point: tuple[int, int] | None


def parse(text, groups):
    missing = set(groups)
    records = []
    for line in text.splitlines():
        page, r, letter, *places = line.split()
        key = (page, int(r), letter)
        if key not in missing:
            raise ValueError("unexpected group")
        missing.remove(key)
        prev = -1
        for q, mark in zip(places, groups[key], strict=True):
            xy = None
            if q != "-":
                x, y = map(int, q.split(","))
                if not prev < x or y < 0:
                    raise ValueError("incorrect order or coordinates")
                xy = x, y
                prev = x
            records.append(Centre(*key, mark, xy))
    if missing:
        raise ValueError("unreported group")
    return records


def read():
    return parse((HERE / "centres.txt").read_text(), sample())


class Comparison(NamedTuple):
    photo: str
    row: tuple[str, int]
    letter: str
    pair: int
    single: int
    side: str
    earlier: bool


def comparisons(records):
    groups = defaultdict(list)
    for i, r in enumerate(records):
        groups[r.page, r.row, r.letter].append(i)
    for (name, row, ch), idx in groups.items():
        for i in idx:
            if records[i].mark.pair:
                for j in idx:
                    if not records[j].mark.pair:
                        side = "right" if records[j].mark.left else "left"
                        yield Comparison(
                            photo(name), (name, row), ch, i, j, side, i < j
                        )
