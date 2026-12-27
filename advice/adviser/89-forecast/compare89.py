"""Leave the original positions frozen while changing the observed hidden pixels."""

import argparse
import json
from collections import Counter
from pathlib import Path
from statistics import mean

import numpy as np

import forecast89 as f
import report89 as report


def viewed(top, below, trim=False):
    if trim:
        top, below = top.copy(), below.copy()
        x, w = f.query_view(top)[1]
        top[:, : x + round(w / 5)] = 0
        below[:, : x + round(w / 5)] = 0
    visible, pos = f.query_view(top)
    return visible, f.reveal(below, pos)


def forecast(tiles, r, h):
    chosen = f.Fit(r["cosine"], r["width"], r["dx"], r["dy"])
    return f.predict(h, f.templates(tiles[r["id"]]), chosen)


def interventions(tiles, r, visible, truth):
    old, new = forecast(tiles, r, len(visible))
    combined = np.vstack((old, new))
    if abs(f.cosine(visible, old) - r["cosine"]) > 1e-5:
        raise ValueError("old fit changed")
    result = {}
    for tag, ink in (
        ("complete", truth),
        ("blank", np.zeros_like(truth)),
        ("mirror", truth[:, ::-1]),
    ):
        result[tag] = round(f.cosine(np.vstack((visible, ink)), combined), 6)
    if abs(result["complete"] - r["complete"]) > 1e-6:
        raise ValueError("complete score changed")
    return {**r, **result}


def pair(data, mode):
    return [
        max((r for r in data[mode] if r["word"] == word), key=lambda r: r["cosine"])
        for word in ("umformung", "formeln")
    ]


def right_ink(tile):
    return bool(np.any(tile[:, f.CANVAS // 2 :] > 0))


def run(path, results):
    meta, tiles, top, below = f.read(path)
    data = json.loads(results.read_text())
    for mode in ("full", "trim"):
        view, truth = viewed(top, below, mode == "trim")
        print(mode, "blank prediction SSE", round(float(np.sum(truth**2)), 3))
        for choice in pair(data, mode):
            r = interventions(tiles, choice, view, truth)
            print(
                r["id"],
                r["word"],
                *(r[tag] for tag in ("cosine", "complete", "blank", "mirror")),
            )
        # Exploratory localization. The second newly visible component
        # is on the right. Does the fit predict ink there at all?
        right = truth[:, f.CANVAS // 2 :]
        for word in ("umformung", "formeln"):
            matches = [r for r in data[mode] if r["word"] == word]
            tails = np.stack(
                [forecast(tiles, r, len(view))[1][:, f.CANVAS // 2 :] for r in matches]
            )
            gains = (right**2).sum() - ((right - tails) ** 2).sum(axis=(1, 2))
            print(
                word,
                len(matches),
                "predict right",
                int((tails.max(axis=(1, 2)) > 0).sum()),
                "improve right over blank",
                int((gains > 0.00001).sum()),
            )
    rows = []
    for r in data["controls"]:
        if "same" not in r:
            continue
        tile = tiles[r["id"]]
        cut = round(0.75 * len(tile))
        view, truth = viewed(tile[:cut], tile[cut:])
        for k in ("same", "other"):
            if r[k]["id"][:3] == r["id"][:3] or meta[r[k]["id"]][0] != r[k]["word"]:
                raise ValueError("wrong source")
            r[k] = interventions(tiles, r[k], view, truth)
            r[k]["right"] = right_ink(forecast(tiles, r[k], len(view))[1])
        r["right"] = right_ink(truth)
        rows.append(r)
    groups = [[r for r in rows if r["ending"] == e] for e in ("ung", "n")]
    for group in groups:
        disagreed = [r for r in group if r["same"]["right"] != r["other"]["right"]]
        print("right", group[0]["ending"], len(disagreed), "disagreements")
        for present in (True, False):
            part = [r for r in disagreed if r["right"] == present]
            print(
                "observed",
                present,
                "n",
                len(part),
                "top",
                sum(report.credit(r, "cosine") for r in part),
                "whole",
                sum(report.credit(r, "complete") for r in part),
                "right",
                sum(r["same"]["right"] == present for r in part),
            )
    print("mode, balanced ung, balanced n, mean, changes to real")
    for tag in ("cosine", "blank", "mirror", "complete"):
        averages = [report.metrics(g, tag) for g in groups]
        odds = Counter(
            report.credit(r, "complete") - report.credit(r, tag) for r in rows
        )
        print(
            tag,
            *(f"{p:.5f}" for p in averages),
            f"{mean(averages):.5f}",
            sorted(odds.items()),
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("private_npz", type=Path)
    ap.add_argument("results", type=Path)
    args = ap.parse_args()
    run(args.private_npz, args.results)
