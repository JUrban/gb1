"""Reconstruct the H26b roster. Optionally compare to the checked-out edition_places."""

import argparse
import inspect
import json
import re
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from evaluate58 import worker
from forecast58 import DIR, PAGES, ROOT, gap, positions, source


def reconstruct():
    pages = json.loads(source(f"{DIR}/answers/third/third_readings.json"))["pages"]
    index, places, repeats = [], {}, []
    for name, rows in sorted(pages.items()):
        p = int(name[1:])
        if p not in PAGES:
            raise ValueError(p)
        index.append({"page": p, "rows": sorted(map(int, rows))})
        for row, votes in sorted(rows.items()):
            text = gap(p)["rows"][row]["text"].replace("<sup>?</sup>", "")
            formulas = re.findall(r"\$[^$]*\$", " ".join(text.split()))
            ways = positions(formulas, [v["text"] for v in votes])
            if not ways:
                raise ValueError((p, row))
            used = {}
            for vote in votes:
                indices = [
                    i
                    for i, f in enumerate(formulas)
                    if f == vote["text"] and i not in used
                ]
                used[indices[0]] = vote
            if any(formulas.count(v["text"]) > 1 for v in votes):
                repeats.append(
                    {
                        "page": p,
                        "row": int(row),
                        "token_indices": [v["token_index"] for v in votes],
                        "ordered_options": [[j + 1 for j in seq] for seq in ways],
                        "assigned": [j + 1 for j in used],
                    }
                )
            for j, f in enumerate(formulas):
                places[p, int(row), j + 1] = (
                    f,
                    used.get(j, {}).get("same_as", "never doubtful"),
                )
    return index, places, repeats


def check_worker(index, places):
    """Use only the worker function in a matching checkout and a temporary index."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import scholar

    if inspect.getsource(scholar.edition_places) not in worker("scripts/scholar.py"):
        raise ValueError(
            "For --compare use the H26b edition_places version (82750238)."
        )
    with TemporaryDirectory() as output:
        base = Path(output)
        (base / "readers").mkdir()
        (base / "readers/d_index.json").write_text(json.dumps(index))
        root = base / DIR
        root.mkdir(parents=True)
        (root / "answers/third").mkdir(parents=True)
        third = "answers/third/third_readings.json"
        (root / third).write_text(source(f"{DIR}/{third}"))
        for entry in index:
            p = entry["page"]
            (root / f"p{p:03}.json").write_text(json.dumps(gap(p)))
        old = scholar.HERE
        try:
            scholar.HERE = output
            rows = scholar.edition_places(output)
        finally:
            scholar.HERE = old
        assert len(rows) == len(places)
        assert places == {
            (x["page"], x["row"], x["n"]): (x["first"], x["same_as"]) for x in rows
        }


def report(compare=False):
    index, places, repeats = reconstruct()
    if compare:
        check_worker(index, places)
    # The two collator edits of n distinguish the insert by position and confidence.
    n_edits = [
        line.split("\t")
        for line in source(f"{DIR}/answers/wave2/c13/page106.edits.tsv").splitlines()
        if line.startswith("r09\tformula\t")
    ]
    return {
        "pages": len(index),
        "rows": sum(len(x["rows"]) for x in index),
        "places": len(places),
        "classes": Counter(x[1] for x in places.values()),
        "rows_with_repeated_voted_text": repeats,
        "p106_r09_worker_order": [places[106, 9, i][1] for i in (1, 2)],
        "p106_r09_collator_mark_cert": [[int(e[2]), int(e[4])] for e in n_edits],
        "p106_r09_vote_cert": json.loads(
            source(f"{DIR}/answers/third/third_readings.json")
        )["pages"]["p106"]["09"][0]["cert"],
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--compare", action="store_true")
    print(json.dumps(report(ap.parse_args().compare), sort_keys=True, indent=2))
