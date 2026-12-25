"""Separate the source of the candidate word. Reweight switches by spelling pair."""

import argparse
import json
from collections import defaultdict
from dataclasses import astuple
from pathlib import Path
from statistics import mean

from cases53 import assemble, folds_data, forced, keep, restore45, score
from measure53 import digest, metrics, sign, summary


def groups(cases):
    slots = {}
    for _, rows in folds_data():
        for raw, _, _ in rows:
            key = tuple(raw["key"])
            if key[0] in restore45.EXPECTED or not keep(key):
                continue
            first = score.words(raw["first"])
            for i, j in enumerate(forced(score.words(raw["ref"]), first)):
                slots[*key, i] = first[j] if j is not None else None
    out = defaultdict(list)
    for t in cases:
        a, b = t.pair
        v = slots[t.address]
        if t.group == "repair":
            if v != b:
                raise ValueError("changed repair")
            origin = "repair"
        elif v == a:
            origin = "first_reference"
        elif v == b:
            origin = "first_image"
        elif v is None:
            origin = "no_unique_first"
        else:
            origin = "third_word"
        out[origin].append(t)
    return out


def rare(cases):
    def margin(t):
        a, b = t.counts
        return min(b, 4) - min(a, 4)

    return {
        "n": len(cases),
        "all": summary(map(margin, cases)),
        "both": summary(margin(t) for t in cases if min(t.counts) > 0),
        "folds_1_2": summary(margin(t) for t in cases if t.fold in (1, 2)),
    }


def macro(cases, measure):
    by_pair = defaultdict(list)
    for t in cases:
        if t.five:
            a, b, c, d = t.five

            def margin(q, a=a, b=b):
                return measure(q, a)[2] - measure(q, b)[2]

            by_pair[tuple(sorted(t.pair))].append(
                (margin(t.target), margin(c), margin(d))
            )

    def points(m):
        return (1, 0, 0.5)[sign(m)]

    def avg(fn):
        return round(mean(mean(fn(*x) for x in rows) for rows in by_pair.values()), 5)

    return {
        "n_pairs": len(by_pair),
        "original": avg(lambda a, b, c: points(a)),
        "fresh": avg(lambda a, b, c: points(b)),
        "opposite": avg(lambda a, b, c: points(-c)),
        "original_order": avg(lambda a, b, c: points(a - c)),
        "fresh_order": avg(lambda a, b, c: points(b - c)),
    }


def run(path):
    cases, _, _ = assemble()
    if (
        digest([astuple(t) for t in cases])
        != json.loads(Path(__file__).with_name("results.json").read_text())["cases"]
    ):
        raise ValueError("comparison set changed")
    strata = groups(cases)
    side = metrics(path)[0]
    return {
        "fewer_examples": {k: rare(v) for k, v in sorted(strata.items())},
        "different_from_first_residual": [
            len(strata["first_image"]),
            len(strata["first_reference"]),
            len(strata["third_word"]) + len(strata["no_unique_first"]),
        ],
        "macro": {
            k: macro([t for t in cases if t.group == k], side)
            for k in ("repair", "residual")
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.path), indent=2))
