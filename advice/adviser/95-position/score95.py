"""Compare later minus earlier runs, with clustered and spelling controls."""

import argparse
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import median

import numpy as np

import collect95 as c

r = c.previous
TARGET = ("108.13.08", "108.13.13", "108.14.07", "108.14.12")


def rounded(x):
    return None if x is None else round(x, 6)


def target():
    windows = r.local_words()[108]
    rows = c.s.words((c.s.edge.inventory()[108], windows))
    tiles = {key: t for key, _, _, status, t in rows if status == "ok"}
    runs = [r.remaining(tiles[k], 0.5) for k in TARGET]
    delta = [runs[1] - runs[0], runs[3] - runs[2]]
    return min(delta), dict(
        keys=TARGET,
        runs=list(map(rounded, runs)),
        delta=list(map(rounded, delta)),
        distances=contrast([tiles[k] for k in TARGET]),
    )


def contrast(tiles):
    f = list(map(r.scoring.features, tiles))
    same = [r.scoring.distance(f[i], f[j]) for i, j in ((0, 2), (1, 3))]
    across = [r.scoring.distance(f[i], f[j]) for i, j in product((0, 2), (1, 3))]
    return {
        name: [
            rounded(max(row[name] for row in same)),
            rounded(min(row[name] for row in across)),
        ]
        for name in ("left", "right")
    }


def signs(deltas, threshold):
    return dict(
        n=len(deltas),
        median=rounded(median(deltas)) if deltas else None,
        positive=sum(x > 0 for x in deltas),
        negative=sum(x < 0 for x in deltas),
        zero=sum(x == 0 for x in deltas),
        at_least=sum(x >= threshold for x in deltas),
        at_most_minus=sum(x <= -threshold for x in deltas),
    )


def paired(pairs, runs, threshold):
    valid = []
    by_page = defaultdict(list)
    by_word = defaultdict(list)
    for a, b in pairs:
        if a.key not in runs or b.key not in runs:
            continue
        delta = runs[b.key] - runs[a.key]
        valid.append(delta)
        by_page[a.page].append(delta)
        by_word[a.word].append(delta)
    return dict(
        selected=len(pairs),
        **signs(valid, threshold),
        page_medians=signs(list(map(median, by_page.values())), threshold),
        word_medians=signs(list(map(median, by_word.values())), threshold),
    )


def parallel(rows, tiles, runs, threshold):
    results = []
    for row in rows:
        ids = [w.key for w in row]
        d = dict(keys=ids, word=row[0].word)
        if all(k in tiles for k in ids):
            d["distances"] = contrast([tiles[k] for k in ids])
        if all(k in runs for k in ids):
            vals = [runs[k] for k in ids]
            ds = [vals[1] - vals[0], vals[3] - vals[2]]
            d.update(delta=list(map(rounded, ds)), both_at_least=min(ds) >= threshold)
        results.append(d)
    counts = {}
    for side in ("left", "right"):
        comparable = [d for d in results if "distances" in d]
        separate = [
            d for d in comparable if d["distances"][side][0] < d["distances"][side][1]
        ]
        counts[side] = dict(
            usable=len(comparable),
            separated=len(separate),
            separated_and_both=sum(d.get("both_at_least", False) for d in separate),
        )
    return dict(
        selected=len(rows),
        usable_runs=sum("delta" in d for d in results),
        both=sum(d.get("both_at_least", False) for d in results),
        **counts,
        rows=results,
    )


def panels(group, tiles, runs, threshold):
    out = {}
    for name in ("row", "geometry"):
        seq = group[name]
        out[name] = paired(seq, runs, threshold)
        out[name + "_e"] = paired(
            [p for p in seq if p[0].word.endswith("e")], runs, threshold
        )
    out["late"] = paired([p for p in group["row"] if p[1].x > 0.75], runs, threshold)
    pos = group["positive"]
    out["positive"] = paired(pos, runs, threshold)
    out["long_right"] = paired([p for p in pos if p[1].x > p[0].x], runs, threshold)
    out["long_left"] = paired([p for p in pos if p[1].x < p[0].x], runs, threshold)
    out["parallel"] = parallel(group["parallel"], tiles, runs, threshold)
    return out


def analyze(folder):
    groups = c.panels()
    expected = {w.key: w.word for w in c.requested(groups)}
    meta = json.loads((folder / "index.json").read_text())
    if expected != {k: v[0] for k, v in meta.items()}:
        raise ValueError("index mismatch")
    with np.load(folder / "tiles.npz", allow_pickle=False) as f:
        tiles = {k: f[k] for k in f.files}
    if set(tiles) != {k for k, v in meta.items() if v[2] == "ok"}:
        raise ValueError("component mismatch")
    runs = {k: y for k, t in tiles.items() if (y := r.remaining(t, 0.5)) is not None}
    threshold, ref = target()
    return dict(
        target=ref,
        status=Counter(v[2] for v in meta.values()),
        no_crossing=len(tiles) - len(runs),
        **{k: panels(g, tiles, runs, threshold) for k, g in groups.items()},
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    print(json.dumps(analyze(ap.parse_args().folder), sort_keys=True, indent=2))
