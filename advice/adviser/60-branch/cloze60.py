"""Optional private reading exercise. All target positions in a row are masked."""

import argparse
import csv
import random
from collections import defaultdict
from pathlib import Path

from sheet60 import ROOT, select


def cloze():
    keys = {key: w for group in select().values() for key, w, _, _ in group}
    byrow = defaultdict(dict)
    rows = {key[:2] for key in keys}
    with (ROOT / "transcription/occurrences.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            k = (int(r["page"]), int(r["line"]))
            if k not in rows:
                continue
            j = int(r["word"])
            if (*k, j) == (22, 20, 10):
                continue
            assert j not in byrow[k] and r["alignment"] == "hand"
            byrow[k][j] = "..." if (*k, j) in keys else (r["norm"] or "?")
    ink_order = sorted(keys)
    random.Random(6035).shuffle(ink_order)
    order = sorted(keys)
    random.Random(6289).shuffle(order)
    for key in order:
        p, i, w = key
        row = byrow[p, i]
        assert row[w] == "..."
        yield (
            1 + ink_order.index(key),
            keys[key],
            " ".join("___" if j == w else row[j] for j in sorted(row)),
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("private_list", type=Path)
    out = ap.parse_args().private_list
    if out.resolve().is_relative_to(ROOT):
        raise ValueError("Keep the reading list outside the repository")
    with out.open("x", encoding="utf-8") as f:
        for i, (_, _, s) in enumerate(cloze(), 1):
            print(f"{i:02d}", s, file=f)
