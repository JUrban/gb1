"""Sensitivity diagnostics after the primary comparison. Development material only."""

import json
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.stats import fisher_exact

from ink54 import decide, describe, evidence
from score54 import coverage, cross, first, load, rank, require, second

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "53-outline"))
from cases53 import folds_data, forced, score


def locate(ref, final, first_read, pair):
    edges = [
        i
        for i, j in enumerate(forced(ref, final))
        if j is not None and (ref[i], final[j]) == pair
    ]
    if len(edges) != 1:
        return "no_match"
    j = list(forced(ref, first_read))[edges[0]]
    if j is None:
        return "first_unaligned"
    return (
        "reference"
        if first_read[j] == pair[0]
        else "chain"
        if first_read[j] == pair[1]
        else "other"
    )


def slots():
    out = {}
    for f, rows in folds_data():
        for r, l, _ in rows:
            key = f, *r["key"]
            require(key not in out, "duplicate archive location")
            out[key] = tuple(map(score.words, (r["ref"], l["strict"], r["first"])))
    return out


@dataclass(frozen=True)
class Observation:
    page: int
    fold: int
    pair: tuple
    panel: str
    coverage: int
    first: str
    opus: int
    sol: int


def votes(rows):
    ct = Counter((r.opus, r.sol) for r in rows)
    return [
        ct[0, 0],
        ct[0, 1],
        ct[1, 0],
        ct[1, 1],
        sum(ct.values()) - sum(ct[a, b] for a in (0, 1) for b in (0, 1)),
    ]


def ranges(rows, key):
    result = []
    for val in {getattr(r, key) for r in rows}:
        sub = [r for r in rows if getattr(r, key) != val]
        diffs = []
        for both in (True, False):
            _, a, b, _, _ = votes(r for r in sub if (r.coverage == 2) == both)
            diffs.append(a - b)
        result.append(diffs)
    return [[min(s), max(s)] for s in zip(*result, strict=True)]


def analyze(rows):
    def split(key):
        return {
            k: [
                votes(
                    r
                    for r in rows
                    if getattr(r, key) == k and (r.coverage == 2) == both
                )
                for both in (True, False)
            ]
            for k in sorted({getattr(r, key) for r in rows})
        }

    def groups(key):
        x, y = [
            {getattr(r, key) for r in rows if (r.coverage == 2) == both}
            for both in (True, False)
        ]
        return {
            "both_sides": len(x),
            "fewer": len(y),
            "overlap": len(x & y),
            "range": ranges(rows, key),
        }

    exact = [r for r in rows if r.coverage == 2]
    fewer = [r for r in rows if r.coverage < 2]
    table = [votes(sub)[1:3] for sub in (exact, fewer)]
    return {
        "votes_by_number_of_exact_sides": [
            votes(r for r in rows if r.coverage == n) for n in (0, 1, 2)
        ],
        "panel": split("panel"),
        "first": split("first"),
        "fold": split("fold"),
        "omissions": {k: groups(k) for k in ("page", "fold", "pair")},
        "opposed": table,
        "fisher_two_sided": round(
            float(fisher_exact(table, alternative="two-sided").pvalue), 7
        ),
    }


def trim(image):
    edge = 16 * 3
    if image.width <= 2 * edge:
        return None, 0
    reduced = image.crop((edge, 0, image.width - edge, image.height))
    if np.asarray(reduced).min() >= 255 * (1 - 0.12):
        return None, 0
    lost = np.asarray(image)[:, np.r_[:edge, image.width - edge : image.width]]
    return describe(reduced), int(np.any(lost < 255 * (1 - 0.12)))


def sensitivity(names, labels, records, small):
    results = []
    for n in names:
        _, full, sides = records[n]
        if not all(sides):
            continue
        primary = labels[n][1]
        short, lost = small[n]
        x, y = evidence([full, short or full], sides)[:, 1]
        results.append(
            {
                "full": rank(decide(x), primary),
                "trimmed": rank(decide(y), primary),
                "fallback": short is None,
                "ink": lost,
            }
        )
    return {
        "matrix": cross(results, "full", "trimmed"),
        "fallback": sum(r["fallback"] for r in results),
        "lost_ink": sum(r["ink"] for r in results),
    }


def run():
    cut = {}

    def visit(name, image, sides):
        if all(sides):
            cut[name] = trim(image)

    data, sig = load(visit=visit)
    labels = first.truth() | second.truth()[0]
    readers = {r: first.choices(r) | second.choices(r) for r in ("opus", "sol")}
    groups, info = coverage(data, labels, readers)
    primary = json.loads(Path(__file__).with_name("results.json").read_text())
    require(
        primary["signature"] == sig and primary["inputs"] == info, "sources changed"
    )
    keys = {}
    for panel, source in (("set_a", first), ("set_b", second)):
        for it in json.loads(source.source("KEY_" + panel + ".json")):
            folder, number = it["id"].split("-")
            keys[f"{panel}/judge_{folder}/items/{number}.png"] = it
    arch = slots()
    rows = []
    for name in groups["dispute"]:
        d = keys[name]
        letter = labels[name][1]
        pair = (d["ref"], d["hyp"])
        require(
            d["cand"][letter] == d["hyp"] and set(pair) == set(d["cand"].values()),
            "mismatched dispute",
        )
        y = locate(*arch[d["fold"], d["page"], d["row"]], pair)
        rows.append(
            Observation(
                d["page"],
                d["fold"],
                tuple(sorted(pair)),
                d["kind"],
                sum(map(bool, data[name][2])),
                y,
                rank(readers["opus"][name], letter),
                rank(readers["sol"][name], letter),
            )
        )
    require(votes(rows) == [63, 16, 3, 18, 18], "published margins")
    return {
        "selection": analyze(rows),
        "trimmed": {
            g: sensitivity(ids, labels, data, cut) for g, ids in groups.items()
        },
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
