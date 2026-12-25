"""Count exposure between questions from H15 routing metadata. No answer files."""

import argparse
import io
import itertools
import json
import re
from collections import defaultdict
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from align52 import h15
from audit52 import published


def structure(key):
    """Use physical row, holder-local token index and candidate occurrence numbers."""
    if len({q["q"] for q in key}) != len(key):
        raise ValueError("duplicate question")
    info = []
    for q in key:
        rows = set()
        places = set()
        for r in q["rows"]:
            row = q["page"], r["page"], r["line"]
            if row in rows or not r["tokens"]:
                raise ValueError("duplicate or empty display")
            rows.add(row)
            for t in r["tokens"]:
                for place in t["places"]:
                    pos = (*row, t["k"], q["collator"], place)
                    if pos in places:
                        raise ValueError("repeated site within a question")
                    places.add(pos)
        info.append((q["judge"], rows, places))
    return info


def conflicts(info, labels):
    shown = defaultdict(list)
    for label, (_, rows, sites) in zip(labels, info, strict=True):
        for row in rows:
            shown[label, row].append({s for s in sites if s[:3] == row})
    shared = 0
    possible = set()
    same_formula = set()
    for displays in shown.values():
        if len(displays) < 2:
            continue
        shared += 1
        for one, other in itertools.permutations(displays, 2):
            possible.update(one - other)
            ids = {s[:4] for s in other}
            same_formula.update(s for s in one - other if s[:4] in ids)
    return {
        "shared_rows_in_folder": shared,
        "visible_on_same_row": len(possible),
        "visible_in_same_formula": len(same_formula),
        "formulas_with_two_masks": len({s[:4] for s in same_formula}),
    }


def inspect_key(key):
    info = structure(key)
    labels = [q[0] for q in info]
    stats = {
        "questions": len(info),
        "question_rows": sum(len(r) for _, r, _ in info),
        "distinct_displays": len({a for _, rows, _ in info for a in rows}),
        "distinct_physical_rows": len({a[1:] for _, rows, _ in info for a in rows}),
        "places": sum(len(s) for _, _, s in info),
        "folders": len(set(labels)),
        "within_folder": conflicts(info, labels),
    }
    if not stats["within_folder"]["shared_rows_in_folder"]:
        return stats
    candidates = 0
    for i, j in itertools.combinations(range(len(info)), 2):
        if labels[i] == labels[j]:
            continue
        test = labels.copy()
        test[i], test[j] = test[j], test[i]
        if not conflicts(info, test)["shared_rows_in_folder"]:
            candidates += 1
    stats["single_swaps_removing_shared_rows"] = candidates
    return stats


def verify_text(folder, key, tables):
    """Check each emitted comparison symbol in its own TeX context. Never return the text."""
    shown = defaultdict(list)
    boxes = 0
    for q in key:
        name = q["page"]
        where = folder / q["judge"] / ("q" + str(q["q"])) / "question.md"
        lines = [s for s in where.read_text().splitlines() if s.startswith("* **x")]
        for line, row in zip(lines, q["rows"], strict=True):
            indices = [i for i, f in enumerate(tables[name]) if f.row == row["line"]]
            math = re.findall(r"\$([^$]+)\$", line)
            for k, tex in zip(indices, math, strict=True):
                f = tables[name][k]
                active = {n for t in row["tokens"] if t["k"] == k for n in t["places"]}
                original = f.x
                expected = tuple(
                    h15.BOX
                    if v == q["collator"] and original[:j].count(v) in active
                    else v
                    for j, v in enumerate(original)
                )
                actual = tuple(h15.fnorm(tex))
                if actual != expected:
                    raise ValueError("unexpected visible symbols")
                boxes += actual.count(h15.BOX)
                shown[q["judge"], name, k].append(actual)
    mixed = 0
    for values in shown.values():
        for column in zip(*values, strict=True):
            mixed += int(h15.BOX in column and len(set(column)) > 1)
    return {"boxes": boxes, "positions_both_boxed_and_visible": mixed}


def replay():
    """Use production packet writer on the difference tables with empty placeholder images."""
    from PIL import Image

    items, _ = published()
    tables = defaultdict(list)
    for f in items:
        tables[f.holder].append(f)
    with TemporaryDirectory() as tmp, ExitStack() as files:
        root = Path(tmp)
        folder = root / "out"
        for sub in ("lines", "pages", "lists"):
            (root / sub).mkdir()
        for name, rows in tables.items():
            tokens = [
                {
                    "text": f.tex,
                    "row": f.row,
                    "pg": name,
                    "struck": False,
                    "second": {"text": f.other or None, "same": False},
                }
                for f in rows
            ]
            (root / "lists" / (name + ".json")).write_text(
                json.dumps({"tokens": tokens})
            )
            lines = [
                {"line": i, "bbox": [0, 0, 16, 16]}
                for i in sorted({f.row for f in rows})
            ]
            (root / "lines" / (name + ".json")).write_text(json.dumps({"lines": lines}))
            Image.new("L", (16, 16), 255).save(root / "pages" / (name + ".png"))
        keyfile = root / "key.json"

        def managed_open(*args, **kwargs):
            return files.enter_context(open(*args, **kwargs))

        with (
            patch.object(h15, "open", managed_open, create=True),
            redirect_stdout(io.StringIO()),
        ):
            h15.cmd_packet(
                [str(folder), str(keyfile), str(root) + ":" + str(root / "lists")]
            )
        files.close()
        key = json.loads(keyfile.read_text())
        counts = inspect_key(key)
        check = verify_text(folder, key, tables)
        if (
            counts["places"] != check["boxes"]
            or counts["within_folder"]["visible_on_same_row"]
            != check["positions_both_boxed_and_visible"]
        ):
            raise ValueError("mask exposure differed")
        return {**counts, "rendered": check}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--packet-key",
        type=Path,
        help="optional worker-local H15 routing file, no answers",
    )
    keypath = p.parse_args().packet_key
    print(
        json.dumps(
            inspect_key(json.loads(keypath.read_text())) if keypath else replay(),
            indent=2,
        )
    )
