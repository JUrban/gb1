"""Check whether the longer proposal already occurs as consecutive raw pieces."""

import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from join112 import BASE, ROOT, fnorm, joined, panel


@dataclass(frozen=True)
class Piece:
    signs: tuple
    line: int
    op: str
    where: str
    certainty: int


def pieces(text):
    """Use only math in the proposed text field, never the reader's explanation."""
    rows = defaultdict(list)
    for line, record in enumerate(text.splitlines(), 1):
        row, op, where, content, certainty, _ = (v.strip() for v in record.split("\t"))
        if op not in ("formula", "insert", "replace", "new"):
            continue
        if not re.fullmatch(r"r\d+", row) or content.count("$") % 2:
            raise ValueError("invalid edit")
        for raw in re.findall(r"\$[^$]*\$", content):
            if signs := tuple(fnorm(raw)):
                rows[int(row[1:])].append(Piece(signs, line, op, where, int(certainty)))
    return rows


def packets(reader, expected):
    """Index by physical leaf. Different leaves can have the same page number."""
    out = {}
    for run in ("N20", "N79"):
        dirs = (BASE / reader / f"{run.lower()}_dirs.txt").read_text().strip()
        for folder in re.split(r"[,\s]+", dirs):
            path = ROOT / folder
            for info in json.loads(
                path.with_name(path.name + "_index.json").read_bytes()
            ):
                file = path / info["pid"] / "edits.tsv"
                if info["run"] == run and file.is_file():
                    name = info["name"]
                    if name in out:
                        raise ValueError("duplicate physical leaf")
                    out[name] = file
    if len(out) != expected:
        raise ValueError("packet inventory changed")
    return out


def chain(seq):
    return tuple(t for part in seq for t in part.signs)


def matches(row, short, long):
    """All exact contiguous decompositions using short as a complete piece."""
    return [
        row[i:j]
        for i in range(len(row))
        for j in range(i + 2, len(row) + 1)
        if any(p.signs == short for p in row[i:j]) and chain(row[i:j]) == long
    ]


def compare(short_row, long_row, short, long):
    smaller = [p for p in short_row if p.signs == short]
    larger = [p for p in long_row if p.signs == long]
    if not (smaller and larger):
        return {
            "missing_short": not smaller,
            "missing_long": not larger,
            "missing_either": True,
        }
    f = matches(short_row, short, long)
    b = matches(short_row[::-1], short, long)
    flags = dict(
        available=True,
        repeated_candidate=len(smaller) > 1 or len(larger) > 1,
        forward=bool(f),
        reverse=bool(b),
        multiple=len(f) > 1,
        row_equal=chain(short_row) == chain(long_row),
        reverse_row_equal=chain(short_row[::-1]) == chain(long_row),
    )
    if len(f) == len(smaller) == len(larger) == 1:
        pieces = f[0]
        flags.update(
            unique=True,
            forward_and_whole_row=flags["row_equal"],
            all_60=min(p.certainty for p in [*pieces, *larger]) >= 60,
            same_edit=len({p.line for p in pieces}) == 1,
            anchored=(
                smaller[0].op == larger[0].op == "formula"
                and smaller[0].where == larger[0].where
                and all(
                    p.line == smaller[0].line
                    or (p.op == "insert" and p.where == "after " + smaller[0].where)
                    for p in pieces
                )
            ),
        )
    return flags


def audit(rows):
    a, b = packets("collation", 92), packets("formulas_second", 54)
    checks = []
    for t in rows:
        if t["kind"] != "ends":
            continue
        pair = []
        for files, side in ((a, "first"), (b, "second")):
            row = pieces(files[t["pg"]].read_text()).get(t["row"], [])
            pair.append((row, tuple(fnorm(t[side]))))
        (small, x), (big, y) = sorted(pair, key=lambda z: len(z[1]))
        checks.append(dict(t, flags=compare(small, big, x, y)))
    if len(checks) != 46:
        raise ValueError("expected 46 pure end disputes")

    def totals(ts):
        flags = Counter()
        for t in ts:
            flags.update({k: int(v) for k, v in t["flags"].items()})
        return dict(
            n=len(ts), physical_rows=len({(t["pg"], t["row"]) for t in ts}), **flags
        )

    confirmed = [t for t in checks if t.get("outcome") and t["arg"] == "first"]
    both = [t for t in confirmed if t["flags"].get("forward")]
    return dict(
        all=totals(checks),
        first_longer=totals([r for r in checks if r["delta"] > 0]),
        second_longer=totals([r for r in checks if r["delta"] < 0]),
        confirmed=totals(confirmed),
        split=panel(both),
        split_contains_first=panel([t for t in both if t["contains_first"]]),
    )


if __name__ == "__main__":
    print(
        json.dumps(
            audit(joined(Path(sys.argv[1]).read_bytes())), sort_keys=True, indent=2
        )
    )
