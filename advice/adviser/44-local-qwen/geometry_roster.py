"""Portable row inventory, with no page image, reading, reference or packet text."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def roster(run, expected=None):
    index = json.loads((run / "pages.json").read_bytes())
    names = [entry["name"] for entry in index]
    if not names or len(set(names)) != len(names) or not all(
            isinstance(k, str) and k not in ("", ".", "..") and Path(k).name == k for k in names):
        raise ValueError("Invalid physical manifest")
    if expected is not None and len(expected) != len(names):
        raise ValueError("Changed page count")
    result = []
    for pos, name in enumerate(names, 1):
        rows = json.loads((run / "lines" / (name+".json")).read_bytes())["lines"]
        boxlist = []
        last = -1
        for row in rows:
            i, box = row["line"], row["bbox"]
            if not (type(i) is int and last < i and isinstance(box, list) and len(box) == 4 and
                    all(type(x) is int for x in box) and 0 <= box[0] < box[2] and 0 <= box[1] < box[3]):
                raise ValueError("Invalid geometry or order")
            boxlist.append(dict(line=i, bbox=box))
            last = i
        # The transfer packet uses ordinary Python JSON spacing inside the page digest.
        h = sha256(json.dumps(boxlist).encode()).hexdigest()
        if expected is not None:
            ref = expected[f"B{pos:03d}"]
            if (ref["rows"], ref["geometry_sha256"]) != (len(boxlist), h):
                raise ValueError("Geometry changed since transfer staging")
        result.append([len(rows), h])
    return result


def summarize(records):
    return dict(pages=len(records), proposed=sum(row[0] for row in records), geometry_sha256=digest(records))


def report(run, split, staged=None):
    staged_34 = None
    if staged:
        staged_34 = {k: v for k, v in json.loads(staged.read_bytes()).items() if k.startswith("B")}
    records = roster(run, staged_34)
    if not 0 < split < len(records):
        raise ValueError("Split must leave two nonempty groups")
    return dict(first=summarize(records[:split]), remaining=summarize(records[split:]), all=summarize(records))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("--split", type=int, default=41)
    p.add_argument("--staged", type=Path, help="optional two-notebook transfer input manifest")
    opt = p.parse_args()
    print(json.dumps(report(opt.run, opt.split, opt.staged), indent=2))
