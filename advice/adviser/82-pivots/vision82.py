"""Transfer study 81 unchanged except for using the ten H71 shown examples only."""

import sys
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import median

import cv2

from packet82 import page, places
from pivots82 import evidence

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "81-cuts"))
from signs81 import BASE, METRICS, describe, ink57  # noqa: E402


def design():
    shown = {}
    queries = {}
    groups = {}
    _, _, labels = evidence()
    for group, p in places():
        k = (p["row"], p["role"])
        if p["use"] == "shown":
            shown[k] = (p["u"], p["v"], p["label"])
        else:
            code = f"{k[0]:02}{k[1]}"
            c = labels[code] if p["use"] == "asked" else p["label"]
            queries[code] = (p["u"], p["v"], c)
            groups[code] = (group, p["use"])
    return shown, queries, groups


def classify(samples, query, shown):
    """As in 81, selecting only shown reference signs."""
    h, feat = query
    distances = {}
    for c in "xy":
        refs = [s for k, s in samples.items() if shown[k][2] == c]
        matches = [ink57.compare(feat, f) for _, f in refs]
        distances[c] = [
            abs(h - median(t for t, _ in refs)),
            min(d for d, _ in matches),
            min(d for _, d in matches),
        ]
    return "".join(
        "x" if a < b else "y" if a > b else "?"
        for a, b in zip(distances["x"], distances["y"], strict=True)
    )


def evaluate():
    cv2.setNumThreads(1)
    gray = cv2.cvtColor(page(), cv2.COLOR_RGB2GRAY)
    shown, queries, groups = design()
    trials = {}
    for setting in product((-0.2, 0, 0.2), (-3, 0, 3), (-3, 0, 3)):
        refs = {k: describe(gray, k, *setting, shown, (0, 0)) for k in shown}
        calls = {}
        for k in queries:
            query = describe(gray, k, *setting, queries, (0, 0))
            calls[k] = (int(query[0]), classify(refs, query, shown))
        trials[setting] = calls
    return queries, groups, trials


def report():
    queries, groups, trials = evaluate()
    print("sign packet use ref height base_calls", *METRICS, "(votes x/y/?)")
    for k, (_, _, c) in queries.items():
        counts = []
        for i in range(3):
            votes = Counter(t[k][1][i] for t in trials.values())
            counts.append("/".join(str(votes[p]) for p in "xy?"))
        print(k, *groups[k], c, *trials[BASE][k], *counts)
    for use in ("hidden", "asked"):
        keys = [k for k in queries if groups[k][1] == use]
        for i, name in enumerate(METRICS):
            errors = {
                s: [k for k in keys if t[k][1][i] != queries[k][2]]
                for s, t in trials.items()
            }
            hits = [len(keys) - len(v) for v in errors.values()]
            print(
                use,
                name,
                "base",
                f"{len(keys) - len(errors[BASE])}/{len(keys)}",
                "range",
                min(hits),
                max(hits),
                "base_misses",
                *errors[BASE],
            )


if __name__ == "__main__":
    report()
