"""Word-bank coverage by type. Supply a training-only --index for the full
geometry filters, otherwise this is a proxy using the public occurrence table.
"""

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


def load(args):
    if args.index:
        with args.index.open(encoding="utf-8") as f:
            rows = [json.loads(line) for line in f if line.strip()]
        if any(r["page"] in args.exclude for r in rows):
            raise ValueError("supply a training-only bank, found excluded page")
        return rows
    with (args.root / "transcription/occurrences.tsv").open(encoding="utf-8") as f:
        return [
            {
                "page": int(r["page"]),
                "line": int(r["line"]),
                "k": int(r["word"]),
                "tok": r["written"],
                "id": r["crop"],
                "logp_char": float(r["logp"]),
                "approx": r["alignment"] != "hand",
            }
            for r in csv.DictReader(f, delimiter="\t")
            if int(r["page"]) not in args.exclude
        ]


def keep_geometry(rows):
    # Reproduce BankLines' minimum width and unusually wide formula neighbours.
    tokens = {(r["page"], r["line"], r["k"]): r["tok"] for r in rows}

    def near(r):
        return any(
            tokens.get((r["page"], r["line"], r["k"] + d), "").startswith("¤") for d in (-1, 1)
        )

    widths = defaultdict(list)
    for r in rows:
        if not near(r):
            widths[r["tok"]].append(r["x1"] - r["x0"])
    pc = float(
        np.quantile(
            [(r["x1"] - r["x0"]) / max(1, len(r["tok"])) for r in rows if not near(r)], 0.85
        )
    )

    def ok(r):
        w = r["x1"] - r["x0"]
        if w < 6:
            return False
        if not near(r) or r["tok"].startswith("¤"):
            return True
        typical = widths[r["tok"]]
        limit = (
            1.4 * float(np.median(typical)) + 8 if len(typical) >= 2 else pc * len(r["tok"]) + 12
        )
        return w <= limit

    return ok


def run(args):
    rows = load(args)
    ok = keep_geometry(rows) if args.index else (lambda r: True)
    threshold = float(np.quantile([r["logp_char"] for r in rows], 0.30))
    c, clean, cut, selected = Counter(), Counter(), Counter(), Counter()
    for r in rows:
        m = re.search("[a-zäöü]+", r["tok"])
        if not m:
            continue
        w = m.group()
        c[w] += 1
        if r.get("approx"):
            continue
        clean[w] += 1
        if r["logp_char"] < threshold:
            continue
        cut[w] += 1
        if ok(r):
            selected[w] += 1
    groups = {}
    for lo, hi in [(1, 1), (2, 2), (3, 9), (10, 10**9), (1, 10**9)]:
        key = "all" if lo == 1 and hi > 1 else "10+" if lo == 10 else f"{lo}–{hi}"
        groups[key] = {
            name: sum(w in bucket for w in c if lo <= c[w] <= hi)
            for name, bucket in [
                ("available", c),
                ("nonapprox", clean),
                ("also_score", cut),
                ("also_geometry", selected),
            ]
            if args.index or name != "also_geometry"
        }
    return {
        "geometry": bool(args.index),
        "rows": len(rows),
        "logp_p30": round(threshold, 6),
        "by_type": groups,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path.cwd())
    ap.add_argument("--index", type=Path)
    ap.add_argument(
        "--exclude",
        type=lambda x: set(map(int, x.split(","))),
        default={25, 45, 64, 85, 91, 113, 30, 53, 89, 118},
    )
    print(json.dumps(run(ap.parse_args()), indent=2, ensure_ascii=False))
