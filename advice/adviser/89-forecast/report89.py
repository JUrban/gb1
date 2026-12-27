"""Print score summaries and compact per-example audit tables."""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from samples89 import OPTIONS


def credit(row, key):
    a, b = row["same"][key], row["other"][key]
    if a == b:
        return 0.5
    return float(a < b if key == "sse" else a > b)


def metrics(rows, field):
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["word"]].append(credit(r, field))
    return mean(map(mean, grouped.values()))


def summary(data):
    print("Window selection", data["status"])
    for mode in ("full", "trim"):
        print(mode)
        for word in OPTIONS:
            vals = sorted(
                (r for r in data[mode] if r["word"] == word), key=lambda r: -r["cosine"]
            )
            for r in vals[: (4 if word == OPTIONS[0] else 1)]:
                print(word, len(vals), r["id"], r["cosine"], r["sse"], r["complete"])
    controls = data["controls"]
    rows = [r for r in controls if "same" in r]
    print(
        "Scored",
        len(rows),
        "of",
        len(controls),
        "pages",
        len({r["id"][:3] for r in rows}),
    )
    combined = []
    for e in ("ung", "n"):
        subset = [r for r in rows if r["ending"] == e]
        print(e, len(subset), "words", len({r["word"] for r in subset}))
        fields = ("cosine", "complete", "sse")
        scores = [metrics(subset, k) for k in fields]
        combined.append(scores)
        print("macro", *(f"{s:.5f}" for s in scores))
        print("raw", *(sum(credit(r, k) for r in subset) for k in fields))
        print(
            "changes",
            sorted(
                Counter(
                    (credit(r, "cosine"), credit(r, "complete")) for r in subset
                ).items()
            ),
        )
        for w in sorted({r["word"] for r in subset}):
            part = [r for r in subset if r["word"] == w]
            print(w, len(part), *(sum(credit(r, k) for r in part) for k in fields))
    print("balanced", *(f"{mean(pair):.5f}" for pair in zip(*combined, strict=True)))


def table(data, mode):
    out = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    metrics = ["cosine", "sse", "complete"]
    if mode == "target":
        names = ["id", "word", "width", "dx", "dy", *metrics]
        out.writerow(["view", *names, "box_xywh"])
        for view in ("full", "trim"):
            for row in data[view]:
                out.writerow(
                    [view, *(row[k] for k in names), ",".join(map(str, row["box"]))]
                )
    else:
        out.writerow(
            [
                "query",
                "word",
                "same_n",
                "other_n",
                "same_id",
                "other_id",
                "rival",
                *(f"{s}_{k}" for s in ("same", "other") for k in metrics),
            ]
        )
        for r in data["controls"]:
            line = [r["id"], r["word"], *r["n"]]
            if "same" in r:
                line += [r["same"]["id"], r["other"]["id"], r["other"]["word"]]
                line += [r[s][k] for s in ("same", "other") for k in metrics]
            else:
                line += ["-"] * 9
            out.writerow(line)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("results", type=Path)
    ap.add_argument("--table", choices=("target", "controls"))
    args = ap.parse_args()
    data = json.loads(args.results.read_text())
    if args.table:
        table(data, args.table)
    else:
        summary(data)
