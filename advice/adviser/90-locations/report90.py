"""Compare word choices and signed margins with the same weights throughout."""

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from score90 import MODES


def load(path):
    with path.open() as stream:
        return [
            {
                k: v if k in ("query", "group", "side") else float(v)
                for k, v in r.items()
            }
            for r in csv.DictReader(stream, delimiter="\t")
        ]


def group(rows):
    groups = defaultdict(lambda: defaultdict(list))
    for r in rows:
        groups[r["group"]][r["side"]].append(r)
    return groups


def values(r):
    return [*(0.5 + 0.5 * r[k] for k in MODES), r["margin_real"] - r["margin_mirror"]]


def combine(vectors):
    return [mean(v) for v in zip(*vectors, strict=True)]


def means(d, pad=False):
    sides = [combine(map(values, part)) for part in d.values()]
    if pad and len(sides) == 1:
        sides.append([0.5] * len(MODES) + [0.0])
    return combine(sides)


def fmt(v):
    return " ".join(f"{x:.5f}" for x in v)


def describe(rows, old):
    print(
        "Questions, unique positions, pages",
        len(rows),
        len({r["query"] for r in rows}),
        len({r["query"][:3] for r in rows}),
    )
    by = group(rows)
    print("Groups, represented sides", len(by), sum(map(len, by.values())))
    print(*MODES, "real-minus-mirror margin")
    scores = {k: means(d) for k, d in by.items()}
    print("Available", fmt(combine(scores.values())))
    if old:
        print(
            "Drop 67.14.01",
            fmt(
                combine(
                    means(g)
                    for g in group(
                        [r for r in rows if r["query"] != "067.14.01"]
                    ).values()
                )
            ),
        )
        print("Contribution to real minus mirror (percentage points)")
        for key, words in sorted(by.items()):
            for w, part in sorted(words.items()):
                diff = [(r["real"] - r["mirror"]) / 2 for r in part]
                if any(diff):
                    print(
                        key,
                        w,
                        len(part),
                        diff.count(1),
                        diff.count(-1),
                        f"{100 * mean(diff) / (len(by) * len(words)):+.4f}",
                    )
    else:
        whole = {k: v for k, v in scores.items() if len(by[k]) == 2}
        print("Both", len(whole), fmt(combine(whole.values())))
        print(
            "Missing side at chance",
            fmt(combine(means(d, pad=True) for d in by.values())),
        )
        diffs = [v[4] - v[5] for v in whole.values()]
        print(
            "Both, asked-fixed wins ties losses",
            sum(x > 1e-10 for x in diffs),
            sum(abs(x) <= 1e-10 for x in diffs),
            sum(x < -1e-10 for x in diffs),
        )
        leave = [(sum(diffs) - x) / (len(diffs) - 1) for x in diffs]
        print("Both, drop one pair, asked-fixed", fmt((min(leave), max(leave))))
        for end in "nser":
            vals = [v for k, v in whole.items() if k.endswith("+" + end)]
            print("Both", end, len(vals), fmt(combine(vals)))
    print("Raw counts")
    for name in MODES:
        c = Counter(r[name] for r in rows)
        print(name, "win tie loss", c[1], c[0], c[-1])
    for left, right in (("mirror", "real"), ("visible", "real"), ("visible", "update")):
        print(
            left,
            "to",
            right,
            "fixed",
            sum(r[left] < r[right] for r in rows),
            "lost",
            sum(r[left] > r[right] for r in rows),
        )
    diff = [values(r)[-1] for r in rows]
    print(
        "Real margin higher tied lower",
        sum(d > 1e-6 for d in diff),
        sum(abs(d) <= 1e-6 for d in diff),
        sum(d < -1e-6 for d in diff),
    )
    part = [r for r in rows if r["opposed"]]
    print(
        "Opposed",
        len(part),
        "win tie loss",
        *(sum(r["asked"] == i for r in part) for i in (1, 0, -1)),
    )
    print(
        "Both wrong about side",
        sum(
            min(abs(r[k]) for k in ["ca", "cb", "actual"]) >= 0.02
            and max(r["ca"] * r["actual"], r["cb"] * r["actual"]) < 0
            for r in rows
        ),
    )
    if not old:
        print("Missing side", *(k for k, v in by.items() if len(v) < 2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("new", type=Path)
    ap.add_argument("old", type=Path)
    args = ap.parse_args()
    for name, path in (("New", args.new), ("Previous", args.old)):
        print(name)
        describe(load(path), name == "Previous")
