"""Join visually derived predictions with the released development votes."""

import json
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

import numpy as np

from cut54 import load, require
from ink54 import decide, evidence

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "44-local-qwen"))
import h19_score as first
import h20_score as second


def rotate(names, records):
    ids = sorted(range(len(names)), key=lambda i: (records[names[i]][1][0], names[i]))
    if len(ids) < 2 or len(names) != len(set(names)):
        raise ValueError("need multiple distinct queries")
    return dict(zip(ids, ids[1:] + ids[:1], strict=True))


def predict(names, records):
    turn = rotate(names, records)
    queries = [records[n][1] for n in names]
    selections = []
    for i, n in enumerate(names):
        sides = records[n][2]
        k = min(map(len, sides))
        equal = [s[:k] for s in sides]
        votes = evidence(queries, sides)
        counts = len(sides[0]) - len(sides[1])
        decisions = {
            "shape": decide(votes[i, 1]),
            "width": decide(votes[i, 0]),
            "more": decide(counts),
            "fewer": decide(-counts),
            "equal": decide(evidence([queries[i]], equal)[0, 1]),
            "rotated": decide(votes[turn[i], 1]),
            "rotated_width": decide(votes[turn[i], 0]),
        }
        null = [decide(row[1]) for j, row in enumerate(votes) if i != j]
        dup = sum(
            np.array_equal(queries[i][1], other[1])
            for j, other in enumerate(queries)
            if i != j
        )
        selections.append((decisions, null, dup))
    return selections


def rank(answer, primary):
    return 0 if answer == primary else 1 if answer in ("A", "B") else 2


def count(values):
    c = Counter(values)
    return [c[i] for i in range(3)]


def cross(rows, key, other):
    return [count(r[other] for r in rows if r[key] == i) for i in range(3)]


def combine(names, records, labels, readers):
    valid = [n for n in names if all(records[n][2])]
    results = predict(valid, records)
    tables = []
    null = []
    duplicates = 0
    for n, (decisions, others, dup) in zip(valid, results, strict=True):
        duplicates += dup
        primary = labels[n][1]
        tables.append(
            {
                k: rank(v, primary)
                for k, v in (decisions | {r: d[n] for r, d in readers.items()}).items()
            }
        )
        null.extend(rank(v, primary) for v in others)
    hist = count(null)
    return {
        "eligibility": [
            sum(sum(map(bool, records[n][2])) == k for n in names) for k in (2, 1, 0)
        ],
        "examples_equal": sum(
            len(records[n][2][0]) == len(records[n][2][1]) for n in valid
        ),
        "repeated_targets": duplicates,
        "eligible": {k: count(row[k] for row in tables) for k in tables[0]},
        "all_swaps": hist,
        "mean_swapped_primary": round(mean((1, 0, 0.5)[v] for v in null), 6),
        "shape_vs": {
            k: cross(tables, "shape", k)
            for k in ("width", "rotated", "equal", "opus", "sol")
        },
        "by_votes": {
            k: count(
                row["shape"] for row in tables if row["opus"] == i and row["sol"] == j
            )
            for i, j, k in (
                (0, 0, "both_primary"),
                (0, 1, "opus_primary"),
                (1, 0, "sol_primary"),
                (1, 1, "both_secondary"),
            )
        },
    }


def coverage(records, labels, readers):
    disputed = second.source("set_b_word_division.json")
    divide = set(json.loads(disputed))
    require(len(divide) == 12, "division exclusions")
    groups = {"planted": [], "control": [], "dispute": []}
    headings = Counter()
    by_type = Counter()
    selection = Counter()
    for n, (kind, side) in labels.items():
        panel, folder, _, number = n.split("/")
        item = folder[-2:] + "-" + number[:2]
        types, _, sides = records[n]
        by_type.update(types)
        headings.update(
            len(s) for k, s in zip(types, sides, strict=True) if k == "exact"
        )
        if item == "r1-19" or item in divide:
            continue
        if panel == "set_c":
            g = "planted"
        elif kind == "control":
            g = "control"
        else:
            g = "dispute"
            o, s = (rank(readers[r][n], side) for r in ("opus", "sol"))
            cat = (
                "unresolved"
                if 2 in (o, s)
                else ("both_chain", "opus_chain", "sol_chain", "both_reference")[
                    2 * o + s
                ]
            )
            selection[cat, sum(map(bool, sides))] += 1
        groups[g].append(n)
    require([len(v) for v in groups.values()] == [66, 16, 118], "roster")
    return groups, {
        "headings": dict(by_type),
        "visible_per_exact": [headings[i] for i in range(4)],
        "disputes_by_judgment": {
            k: [selection[k, i] for i in (2, 1, 0)]
            for k in sorted({k for k, i in selection})
        },
    }


def audit_a(records):
    planned = []
    for it in json.loads(first.source("KEY_set_a.json")):
        f, num = it["id"].split("-")
        path = f"set_a/judge_{f}/items/{num}.png"
        types, _, sides = records[path]
        for letter, kind, cuts in zip("AB", types, sides, strict=True):
            if kind == "exact":
                words = it["ex"][letter]
                require(
                    words
                    and set(words) == {it["cand"][letter]}
                    and len(words) >= len(cuts),
                    "example key",
                )
                planned.append((len(words), len(cuts)))
    return [[planned.count((i, j)) for j in range(4)] for i in (1, 2, 3)]


def main():
    records, signature = load()
    labels = first.truth() | second.truth()[0]
    readers = {r: first.choices(r) | second.choices(r) for r in ("opus", "sol")}
    require(
        records.keys()
        == labels.keys()
        == readers["opus"].keys()
        == readers["sol"].keys(),
        "inputs",
    )
    groups, info = coverage(records, labels, readers)
    out = {
        "signature": signature,
        "inputs": info,
        "planned_visible_a": audit_a(records),
    }
    for name, ids in groups.items():
        out[name] = combine(sorted(ids), records, labels, readers)
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, sort_keys=True))
