"""Count possible routing conflicts using edit addresses only. No transcription or rendered text."""

import argparse
import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "annotations/ms1927/collation"


@dataclass(frozen=True)
class Event:
    kind: str
    row: int
    dest: tuple[int, int]
    span: tuple[int, int] | None = None


def parse(line, threshold=60):
    fields = line.strip("\n").split("\t")
    if len(fields) < 5 or fields[1].strip().lower() not in ("move", "insert", "new"):
        return None
    kind = fields[1].strip().lower()
    certainty = re.sub(r"[^0-9.]", "", fields[4])
    if int(float(certainty or "0")) < threshold:
        return None
    row = int(re.fullmatch(r"r(\d+)", fields[0].strip())[1])
    where = fields[2].strip()
    if kind == "insert":
        return Event(kind, row, (row, int(re.search(r"\d+", where)[0])))
    target = re.search(r"r(\d+)\s*[:,]\s*(\d+)", where if kind == "new" else fields[3])
    if not target:
        raise ValueError("malformed destination")
    dest = tuple(map(int, target.groups()))
    if kind == "new":
        return Event(kind, row, dest)
    positions = list(map(int, re.findall(r"\d+", where)))
    start = positions[0]
    end = max(start, positions[1]) if len(positions) > 1 else start
    return Event(kind, row, dest, (start, end))


def counts(lines):
    events = [e for line in lines if (e := parse(line))]
    moves = [e for e in events if e.kind == "move"]
    added = [e for e in events if e.kind == "new"]
    inserts = [e for e in events if e.kind == "insert"]
    groups = Counter(e.dest for e in moves + added)
    all_groups = Counter(e.dest for e in events)
    move_dest = {e.dest for e in moves}
    overlap = sum(
        1
        for m in moves
        for i in inserts
        if m.row == i.row
        and (m.span[0] <= i.dest[1] <= m.span[1] or i.dest[1] == 0 and m.span[0] == 1)
    )
    return Counter(
        pages=1,
        move=len(moves),
        new=len(added),
        insert=len(inserts),
        repeated_move_new=sum(v > 1 for v in groups.values()),
        repeated_with_move=sum(all_groups[k] > 1 for k in move_dest),
        repeated_any=sum(v > 1 for v in all_groups.values()),
        insert_on_moved_word=overlap,
        new_other_row=sum(e.row != e.dest[0] for e in added),
        new_from_positive_other_row=sum(
            e.row != 0 and e.row != e.dest[0] for e in added
        ),
        new_to_row_zero=sum(e.dest[0] == 0 for e in added),
    )


def published():
    """Follow only the two release lists and map. Two superseded index entries have no edit file."""
    selection = json.loads((DATA / "edition_map.json").read_text())
    v1 = set((DATA / "n79_v1_names.txt").read_text().strip().split(","))
    found = {}
    for run in ("n79", "n20"):
        dirs = (DATA / f"{run}_dirs.txt").read_text().replace(",", " ").split()
        for d in dirs:
            folder = ROOT / d
            if folder.parent != DATA / "collators":
                raise ValueError("unexpected packet folder")
            for item in json.loads(Path(str(folder) + "_index.json").read_text()):
                name = item["name"]
                if (
                    name not in selection
                    or (name not in v1 and item["number"] != selection[name])
                    or item.get("run") != run.upper()
                ):
                    raise ValueError("not an edition entry")
                if not re.fullmatch(r"page\d+", item["pid"]):
                    raise ValueError("bad packet index")
                path = folder / item["pid"] / "edits.tsv"
                if path.exists():
                    if name in found:
                        raise ValueError("duplicate edits")
                    found[name] = path
    if set(found) != set(selection) or len(found) != 92:
        raise ValueError("different release")
    return list(found.values())


def aggregate(paths):
    totals, pages = Counter(), Counter()
    for path in paths:
        with path.open() as f:
            c = counts(f)
        pages["any_of_three"] += int(
            bool(
                c["repeated_move_new"]
                or c["insert_on_moved_word"]
                or c["new_other_row"]
            )
        )
        totals.update(c)
        pages.update({k: int(v > 0) for k, v in c.items() if k != "pages"})
    return {"counts": totals, "pages_with": pages}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "files",
        nargs="*",
        type=Path,
        help="optional explicit list, one edits.tsv per page",
    )
    opt = parser.parse_args()
    if opt.files:
        if len(set(opt.files)) != len(opt.files):
            raise ValueError("duplicate file")
        report = aggregate(opt.files)
    else:
        report = {
            "published_1927": aggregate(published()),
            "119": aggregate(
                [ROOT / "annotations/collation_2930/c4/page119/edits.tsv"]
            ),
        }
    print(json.dumps(report, indent=2))
