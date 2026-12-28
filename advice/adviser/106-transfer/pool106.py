"""Recreate the sample from agreed development edits, without using the transcription."""

import json
import re
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACKETS = ROOT / "annotations/ms1927"
FIRST = PACKETS / "collation"
SECOND = PACKETS / "formulas_second"
PRIOR = HERE.parent / "105-flanks"
sys.path.insert(0, str(PRIOR))
import flanks105 as f  # noqa: E402

PAGES = f.v.h.pages
LETTER = re.compile(r"(?<![a-zA-Z\\])[A-Za-z](?![A-Za-z])|(?<=E)[A-Za-z](?=\))")


def photo(name):
    if not re.fullmatch(r"IMG_[0-9]+_[LRS]", name):
        raise ValueError("invalid page name")
    return name[:-2]


SKIP = {
    photo(name) for name in (FIRST / "n79_v1_names.txt").read_text().strip().split(",")
}
if len((FIRST / "n79_v1_names.txt").read_text().strip().split(",")) != 10:
    raise ValueError("reserved list changed")


def folders(base):
    for run in ("n79", "n20"):
        for name in re.split(r"[,\s]+", (base / f"{run}_dirs.txt").read_text().strip()):
            folder = ROOT / name
            for entry in json.loads(
                folder.with_name(folder.name + "_index.json").read_text()
            ):
                if photo(entry["name"]) not in SKIP:
                    yield entry, folder / entry["pid"]


def edits(base):
    values = defaultdict(list)
    for entry, folder in folders(base):
        file = folder / "edits.tsv"
        if not file.exists():
            continue
        for line in file.read_text().splitlines():
            fields = line.split("\t")
            if len(fields) < 5 or fields[1] != "formula":
                continue
            row, _, word, text, certainty = fields[:5]
            if re.fullmatch(r"r\d+", row) and word.isdigit() and certainty.isdigit():
                values[entry["name"], int(row[1:]), int(word)].append(
                    (re.sub(r"\s+", "", text), int(certainty))
                )
    return values


class Mark(NamedTuple):
    word: int
    index: int
    left: bool
    right: bool

    @property
    def pair(self):
        return self.left and self.right


def select(first, second):
    groups = defaultdict(list)
    for key in sorted(first.keys() & second.keys()):
        name, row, word = key
        if photo(name) in SKIP or len(first[key]) != 1 or len(second[key]) != 1:
            continue
        ((a, c),) = first[key]
        ((b, d),) = second[key]
        if min(c, d) < 80 or a != b:
            continue
        for m in LETTER.finditer(a):
            left = a[: m.start()].endswith("(")
            right = a[m.end() :].startswith(")")
            if left or right:
                groups[name, row, m[0]].append(Mark(word, m.start(), left, right))
    return {k: v for k, v in groups.items() if 0 < sum(x.pair for x in v) < len(v)}


def sample():
    return select(edits(FIRST), edits(SECOND))


def camera(name):
    stem = photo(name)
    if stem in SKIP:
        raise ValueError("reserved photograph")
    side = name[-1]
    with tempfile.TemporaryDirectory() as out:
        items = PAGES.extract(
            ROOT / f"photos/PB-Vorl1927/{stem}.jpeg", out, single=side == "S"
        )
        (page,) = [r for r in items if r.side == side]
        return PAGES.load_rgb(page.out)
