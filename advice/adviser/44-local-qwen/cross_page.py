"""Audit partial and complete coverage with synthetic tokens only."""
from collections import Counter
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts/ms1927"))
import collate as C


def token(page, word):
    return dict(pg=page, row=1, k=1, text=word, struck=False)


def edit(op, text):
    return dict(row=1, op=op, where="1", text=text, cert=95, src="example", seen="test")


def case(which, both_blocks, variant):
    with patch.object(C, "a", C.Ctx()), patch.object(C, "page_rows", return_value={1}):
        a = C.a
        a.run = a.lists_of = "synthetic"
        a.names = ["A", "B"]
        a.mapping = {"A": 1, "B": 2 if both_blocks else 1}
        a.nums = [1, 2] if both_blocks else [1]
        a.holders = {"B": ["A"]}
        old = {"word": "drei", "read": "$x$", "mark": "¤", "type": "¤"}[variant]
        a.lists = {"A": [token("A", "eins"), token("B", old)], "B": []}
        target = ("w", "zwei") if variant == "word" else ("m", "x")
        a.fkey = {"1": [("w", "eins"), target], "2": []}
        a.refnc = {1: "eins zwei" if variant == "word" else "eins ¤", 2: ""}
        a.ref = [dict(page=n, text=a.refnc[n]) for n in a.nums]
        changes = {name: [] for name in which}
        if "B" in which and variant in ("word", "type"):
            changes["B"].append(edit("replace", "zwei") if variant == "word" else edit("formula", "$x$"))
        totals, kinds = Counter(), Counter()
        for b in a.nums:
            counts, T, _ = C.tally(b, changes, 0)
            totals.update(counts)
            for breakdown in T.values():
                kinds.update(breakdown)
        return dict(n=totals["fn"], exact=totals["fx"], unread=totals["fun"], edits=totals["edits"],
                    repairs=kinds["repairs"], neutral=kinds["no change in the count"],
                    word_gain=totals["e0"]-totals["e1"])


def report():
    return {shape: {variant: {which: case(which, split, variant) for which in ("A", "B", "AB")}
                    for variant in ("read", "mark", "type", "word")}
            for shape, split in (("together", False), ("apart", True))}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
