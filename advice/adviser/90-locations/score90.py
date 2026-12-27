"""Reveal the lower observations after freezing locations and reference transforms."""

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

import ask90 as q

f = q.f
THRESHOLD = 0.02
MODES = ("visible", "blank", "real", "mirror", "asked", "fixed", "update")


def sign(x):
    return int(x > 0) - int(x < 0)


def vote(a, b, t):
    if abs(a - b) < THRESHOLD or abs(t) < THRESHOLD:
        return 0
    return sign((a - b) * t)


def measure(top, truth, forecasts, correct, where):
    """correct=1 when the first spelling is the indexed answer, -1 otherwise."""
    (a, c), (b, d) = forecasts
    if q.location(c, d) != where:
        raise ValueError("rectangle changed")
    left, right = f.cosine(top, a), f.cosine(top, b)
    gaps = {"visible": left - right}
    array_a = np.vstack((a, c))
    array_b = np.vstack((b, d))
    for tag, observed in (
        ("blank", np.zeros_like(truth)),
        ("real", truth),
        ("mirror", truth[:, ::-1]),
    ):
        query = np.vstack((top, observed))
        gaps[tag] = f.cosine(query, array_a) - f.cosine(query, array_b)
    # The real-minus-mirror margin has a closed form that uses only
    # the antisymmetric part of the hidden ink. Cross-check every trial.
    difference = truth - truth[:, ::-1]
    dot = float(
        np.sum(difference * (c / np.linalg.norm(array_a) - d / np.linalg.norm(array_b)))
        / np.linalg.norm(query)
    )
    if abs(dot - (gaps["real"] - gaps["mirror"])) > 2e-5:
        raise AssertionError("margin identity")
    deltas = np.stack([q.contrast(t) for t in (c, d, truth)])
    p, r, t = deltas[:, where]
    asked = vote(p, r, t)
    fixed = vote(*deltas[:, q.FIXED])
    decision = {name: sign(x) for name, x in gaps.items()}
    decision.update(
        asked=asked,
        fixed=fixed,
        update=asked if asked and abs(gaps["visible"]) <= 0.05 else decision["visible"],
    )
    return {
        **{name: correct * v for name, v in decision.items()},
        "opposed": int(p * r < 0 and min(abs(p), abs(r)) >= THRESHOLD),
        "ca": round(p, 6),
        "cb": round(r, 6),
        "actual": round(t, 6),
        **{f"margin_{k}": round(correct * v, 7) for k, v in gaps.items()},
    }


def observed(tile):
    cut = round(0.75 * len(tile))
    view, pos = f.query_view(tile[:cut])
    return view, f.reveal(tile[cut:], pos)


def scores_new(path, questions):
    tiles, source, by = q.load(path)
    with questions.open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    expected = [(k, a, b) for a, b in q.c.inventory()[0] for k in by[a] + by[b]]
    if [(r["query"], r["a"], r["b"]) for r in rows] != expected:
        raise ValueError("wrong questions")
    for row in rows:
        key, a, b = row["query"], row["a"], row["b"]
        banks = q.banks(key, a, b, source, by)
        if int(row["k"]) != len(banks[0]):
            raise ValueError("wrong reference count")
        if not banks[0]:
            continue
        top, truth = observed(tiles[key])
        predictions = []
        for side, bank in zip(("a", "b"), banks, strict=True):
            k = row["ref_" + side]
            if k not in bank or source[k] == source[key]:
                raise ValueError("wrong reference")
            width, dx, dy = [int(row[v + "_" + side]) for v in ("width", "dx", "dy")]
            predictions.append(
                f.predict(len(top), f.templates(tiles[k]), f.Fit(0.0, width, dx, dy))
            )
        xy = int(row["x"]), int(row["y"])
        correct = 1 if key in by[a] else -1
        yield dict(
            query=key,
            group=a + "+" + b[-1],
            side="base" if correct == 1 else "long",
            **measure(top, truth, predictions, correct, q.RECTS.index(xy)),
        )


def scores_old(path, scores):
    meta, tiles, _, _ = f.read(path)
    data = json.loads(scores.read_text())
    for row in data["controls"]:
        if "same" not in row:
            continue
        key = row["id"]
        view, truth = observed(tiles[key])
        predictions = []
        for name in ("same", "other"):
            rec = row[name]
            k = rec["id"]
            if k[:3] == key[:3] or meta[k][0] != rec["word"]:
                raise ValueError("bad old reference")
            reg = f.Fit(rec["cosine"], rec["width"], rec["dx"], rec["dy"])
            old, new = f.predict(len(view), f.templates(tiles[k]), reg)
            if abs(f.cosine(view, old) - rec["cosine"]) > 1e-5:
                raise ArithmeticError("old fit changed")
            if (
                abs(
                    f.cosine(np.vstack((view, truth)), np.vstack((old, new)))
                    - rec["complete"]
                )
                > 1e-5
            ):
                raise ArithmeticError("old replay failed")
            predictions.append((old, new))
        where = q.location(*(p[1] for p in predictions))
        yield dict(
            query=key,
            group=row["ending"],
            side=row["word"],
            **measure(view, truth, predictions, 1, where),
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("words", type=Path)
    ap.add_argument(
        "input",
        type=Path,
        help="questions.tsv, or the study 89 results JSON with --old",
    )
    ap.add_argument("--old", action="store_true")
    args = ap.parse_args()
    rows = list((scores_old if args.old else scores_new)(args.words, args.input))
    wr = csv.DictWriter(
        sys.stdout, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n"
    )
    wr.writeheader()
    wr.writerows(rows)
