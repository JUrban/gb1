"""Select fixed paired examples, one control and eligible disputed positions."""

import csv
import json
import sys
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / k) for k in ("113-styles", "106-transfer")]
import coverage113 as c  # noqa: E402
import pool106 as photos  # noqa: E402
from join112 import H94, check94  # noqa: E402

src = c.src


@dataclass(frozen=True)
class Site:
    leaf: str
    row: int
    word: int
    pos: int
    plain: tuple
    group: str
    pair: int = 0
    fraktur: bool | None = None

    @property
    def code(self):
        return sha256(
            f"114|{self.leaf}|{self.row}|{self.word}|{self.pos}".encode()
        ).hexdigest()[:12]

    @property
    def base(self):
        return self.plain[self.pos]

    @property
    def photo(self):
        return photos.photo(self.leaf)


def words(files, leaf, row):
    if src.excluded(leaf) or photos.photo(leaf) in photos.SKIP:
        raise ValueError("reserved photo")
    left, right = (src.edits(file) for file in files[leaf])
    for key in sorted(left.keys() & right.keys()):
        if key[0] == row and len(left[key]) == len(right[key]) == 1:
            yield (
                key[1],
                tuple(src.fnorm(left[key][0][0])),
                tuple(src.fnorm(right[key][0][0])),
            )


def control(files):
    check94()
    targets = [
        r
        for r in csv.DictReader(
            (H94 / "places.tsv").read_text().splitlines(), delimiter="\t"
        )
        if r["kind"] == "control"
        and any(
            t.startswith("FR") and t[-1].islower()
            for t in src.fnorm(r["first reading or key"])
        )
    ]
    (r,) = targets
    leaves = json.loads((src.A / "ms1927/collation/edition_map.json").read_bytes())
    (leaf,) = [name for name, n in leaves.items() if n == int(r["page"])]
    row = int(r["row"])
    # Recover the unique agreed mark in the original packets.
    ((word, x, y),) = [
        t
        for t in words(files, leaf, row)
        if t[1] == t[2] == tuple(src.fnorm(r["first reading or key"]))
    ]
    plain = tuple(src.plain_letters(x))
    if len(plain) != len(x):
        raise ValueError("control position changed")
    return [
        Site(leaf, row, word, i, plain, "control")
        for i, z in enumerate(x)
        if z.startswith("FR") and z[-1].islower()
    ]


def disputes(files, counts):
    display = {
        k: pair
        for n in (1, 2)
        for page in src.p.parse((src.p.H92 / f"opus_{n}/pages.md").read_text())
        for k, pair in page.pairs.items()
    }
    for item in json.loads((src.p.H92 / "outcome.json").read_bytes())["places"]:
        leaf, row = item["pg"], item["row"]
        a, b = display[item["id"]]
        if src.excluded(leaf) or not src.contrast((a, b)):
            continue
        pos = [
            i
            for i, (x, y) in enumerate(zip(a, b, strict=True))
            if x != y and x[-1] in ("a", "b")
        ]
        if not pos:
            continue
        counts["eligible_questions"] += 1
        counts["eligible_occurrences"] += len(pos)
        candidates = [
            word for word, x, y in words(files, leaf, row) if {x, y} == {a, b}
        ]
        if len(candidates) != 1:
            counts["without_unique_mark"] += 1
            continue
        for i in pos:
            yield Site(
                leaf, row, candidates[0], i, tuple(src.plain_letters(a)), "dispute"
            )


def sample():
    pairs, _ = c.review_candidates()
    result = [
        Site(e.leaf, e.row, e.word, e.pos, e.plain, "example", i, e.fraktur)
        for i, pair in enumerate(pairs, 1)
        for e in pair
    ]
    files = src.files27()
    counts = Counter()
    result.extend(control(files))
    result.extend(disputes(files, counts))
    if len({t.code for t in result}) != len(result) or any(
        src.excluded(t.leaf) for t in result
    ):
        raise ValueError("duplicate or reserved site")
    for g in ("example", "control", "dispute"):
        sel = [r for r in result if r.group == g]
        counts[g] = dict(
            letters=Counter(r.base for r in sel),
            rows=len({(r.leaf, r.row) for r in sel}),
            photos=len({r.photo for r in sel}),
        )
    return sorted(result, key=lambda t: t.code), dict(counts)


def neighbors(items):
    """Add the next a in the pattern = a & ( a ), never as training."""
    for t in items:
        i = t.pos
        if (
            t.group == "example"
            and i > 0
            and t.plain[i - 1 : i + 5] == ("=", "a", "&", "(", "a", ")")
        ):
            yield Site(t.leaf, t.row, t.word, i + 3, t.plain, "neighbor")


def checks():
    """Exploratory negative controls after seeing the first results."""
    pairs, pool = c.review_candidates()
    used = {(e.leaf, e.row) for pair in pairs for e in pair}
    rows = [
        Site(e.leaf, e.row, e.word, e.pos, e.plain, "check", fraktur=e.fraktur)
        for e in pool
        if e.base == "a"
        and (e.leaf, e.row) not in used
        and e.pos
        and e.plain[e.pos - 1] == "="
    ]
    if (
        len({(t.leaf, t.row) for t in rows}) != len(rows)
        or len(rows) != 7
        or any(t.fraktur for t in rows)
    ):
        raise ValueError("negative controls changed")
    return sorted(rows, key=lambda t: t.code)


if __name__ == "__main__":
    print(json.dumps(sample()[1], sort_keys=True, indent=2))
