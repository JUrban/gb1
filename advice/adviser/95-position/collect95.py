"""Choose same-spelling position controls by index, then extract components off-tree."""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "94-dinge"))
import robust94 as previous  # noqa: E402

s = previous.c.s
EXCLUDE = previous.c.SKIP | {108, 123}


@dataclass(frozen=True, order=True)
class Word:
    page: int
    line: int
    k: int
    word: str
    box: tuple
    width: int
    approx: bool

    @property
    def key(self):
        return f"{self.page:03}.{self.line:02}.{self.k:02}"

    @property
    def x2(self):
        return self.box[0] + self.box[2]

    @property
    def x(self):
        return self.x2 / (2 * self.width)


def inventory():
    pages = s.edge.inventory()
    doubts = {
        (w["page"], w["line"], w["k"])
        for w in json.loads((ROOT / "config/label_doubts.json").read_text())["words"]
    }
    out = []
    with (ROOT / "transcription/occurrences.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            a = tuple(int(row[k]) for k in ("page", "line", "word"))
            label = row["norm"]
            if (
                a[0] in EXCLUDE
                or a in doubts
                or row["alignment"] not in {"hand", "hand~"}
            ):
                continue
            if len(label) < 3 or not label.isalpha():
                continue
            out.append(
                Word(
                    *a,
                    label,
                    tuple(map(int, row["bbox"].split(","))),
                    pages[a[0]]["size"][0],
                    row["alignment"] == "hand~",
                )
            )
    if len(out) != len({w.key for w in out}):
        raise ValueError("non-unique address")
    return sorted(out)


def far(a, b):
    # Integer comparison keeps exact ties at 15 percent.
    return (b.x2 - a.x2) * 10 >= 3 * a.width


def match_key(pair):
    a, b = pair
    return abs(100 * a.x2 - 124 * a.width) + abs(100 * b.x2 - 172 * b.width), a, b


def select(words):
    rows = defaultdict(list)
    pages = defaultdict(list)
    for w in sorted(words):
        rows[w.page, w.word, w.line].append(w)
        pages[w.page, w.word].append(w)
    sets = {"row": [], "geometry": [], "parallel": [], "positive": []}
    repeated = defaultdict(list)
    for (p, word, _), items in sorted(rows.items()):
        if len(items) < 2:
            continue
        a, b = items[0], items[-1]
        repeated[p, word].append((a, b))
        if far(a, b):
            sets["row"].append((a, b))
    for pairs in repeated.values():
        if len(pairs) >= 2:
            first, second = min(
                combinations(pairs, 2),
                key=lambda ab: (ab[1][0].line - ab[0][0].line, ab),
            )
            sets["parallel"].append(first + second)
    for (p, word), items in sorted(pages.items()):
        allowed = [
            (a, b)
            for a, b in product(items, repeat=2)
            if a.x <= 0.70 and b.x >= 0.75 and far(a, b)
        ]
        if allowed:
            sets["geometry"].append(min(allowed, key=match_key))
        if word.endswith("e") and (p, word + "n") in pages:
            sets["positive"].append(
                min(
                    product(items, pages[p, word + "n"]),
                    key=lambda ab: (abs(ab[0].x2 - ab[1].x2), ab),
                )
            )
    return sets


def panels():
    words = inventory()
    return {
        "hand": select([w for w in words if not w.approx]),
        "inclusive": select(words),
    }


def requested(groups):
    return {
        word
        for g in groups.values()
        for seq in g.values()
        for row in seq
        for word in row
    }


def build(folder, workers):
    if folder.resolve().is_relative_to(ROOT):
        raise ValueError("choose a new external directory")
    folder.mkdir(parents=True, exist_ok=False)
    pages = s.edge.inventory()
    groups = panels()
    by_page = defaultdict(list)
    for w in sorted(requested(groups)):
        by_page[w.page].append((w.key, w.word, w.box))
    jobs = [(pages[p], v) for p, v in sorted(by_page.items())]
    data, meta = {}, {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for result in pool.map(s.words, jobs):
            for key, word, box, status, tile in result:
                meta[key] = [word, box, status]
                if tile is not None:
                    data[key] = tile
    np.savez_compressed(folder / "tiles.npz", **data)
    (folder / "index.json").write_text(json.dumps(meta, sort_keys=True))
    print(len(jobs), "pages", Counter(v[2] for v in meta.values()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    build(args.folder, args.workers)
