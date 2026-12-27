"""Evaluate short-only galleries, the reverse task and the post-panel hump check."""

import argparse
import json
import math
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

import cv2
import numpy as np

import collect94 as c

VIEWS = ("right", "left", "whole")
METRICS = (*VIEWS, "width", "hump")


def hump(tile):
    """Largest interior peak above both its flanks, y increasing down."""
    h, w = tile.shape
    ys = [float(np.median(np.flatnonzero(tile[:, x]))) for x in range(3 * w // 5, w)]
    peaks = [min(max(ys[:i]), max(ys[i + 1 :])) - ys[i] for i in range(1, len(ys) - 1)]
    return max([0.0, *peaks]) / h


def features(tile):
    t = cv2.resize(tile.astype(np.float64), (48, 24), interpolation=cv2.INTER_AREA)
    t = cv2.GaussianBlur(t, (7, 7), 1)
    views = (t[:, 24:], t[:, :24], t)
    result = {
        k: v.ravel() / np.linalg.norm(v) for k, v in zip(VIEWS, views, strict=True)
    }
    result.update(width=math.log(tile.shape[1]), hump=hump(tile))
    return result


def distance(a, b):
    d = {k: 1 - float(a[k] @ b[k]) for k in VIEWS}
    d["width"] = abs(a["width"] - b["width"])
    return d


def nearest(key, bank, feat):
    distances = [distance(feat[key], feat[r]) for r in bank]
    return {k: min(d[k] for d in distances) for k in (*VIEWS, "width")}


def bank_for(side, a, b, meta):
    forbidden = {meta[a]["photo"], meta[b]["photo"]}
    seen = set()
    bank = []
    for key in sorted(side):
        photo = meta[key]["photo"]
        if photo in forbidden or photo in seen or meta[key]["status"] != "ok":
            continue
        seen.add(photo)
        bank.append(key)
        if len(bank) == 4:
            break
    return bank


def credit(difference):
    if abs(difference) < 1e-10:
        return 0.5
    return float(difference > 0)


def compare(a, b, bank, reverse, feat):
    left, right = nearest(a, bank, feat), nearest(b, bank, feat)
    sign = -1 if reverse else 1
    wins = {k: credit(sign * (right[k] - left[k])) for k in left}
    # The extra diagnostic is intrinsic, independent of the gallery.
    wins["hump"] = credit(feat[b]["hump"] - feat[a]["hump"])
    return wins


def transfer(bases, meta, feat):
    byword = defaultdict(list)
    for k in sorted(feat):
        byword[meta[k]["word"]].append(k)
    groups = {
        s: defaultdict(Counter)
        for s in ("short", "matched_short", "matched_long", "ge", "excluded_ge")
    }
    for base in bases:
        short, long = byword[base], byword[base + "n"]
        for a, b in product(short, long):
            if meta[a]["photo"] == meta[b]["photo"]:
                continue
            pool = bank_for(short, a, b, meta)
            back = bank_for(long, a, b, meta)
            if base.endswith("ge"):
                # Preserve all cross-photo ge/gen comparisons for the direct hump score.
                groups["ge"][base].update(
                    n=1, hump=credit(feat[b]["hump"] - feat[a]["hump"])
                )
            if not pool:
                continue
            d = compare(a, b, pool, False, feat)
            groups["short"][base].update(n=1, **d)
            if not base.endswith("ge"):
                groups["excluded_ge"][base].update(n=1, **d)
            if back:
                groups["matched_short"][base].update(n=1, **d)
                groups["matched_long"][base].update(
                    n=1, **compare(a, b, back, True, feat)
                )
    return groups


def summarize(group):
    n = sum(d["n"] for d in group.values())
    if not n:
        return dict(pairs=0, comparisons=0)
    summary = dict(pairs=len(group), comparisons=n)
    for k in METRICS:
        if not all(k in d for d in group.values()):
            continue
        means = [d[k] / d["n"] for d in group.values()]
        summary[k] = dict(
            macro=round(sum(means) / len(means), 5),
            pooled=round(sum(d[k] for d in group.values()) / n, 5),
            above=sum(v > 0.5 for v in means),
            tied=sum(v == 0.5 for v in means),
        )
    return summary


def panel(meta, feat):
    ids = c.panel_ids(meta)
    assert set(ids) == c.GALLERY | c.TARGETS | {"108.12.04", "108.12.09", "123.04.02"}
    bank = sorted(c.GALLERY)
    rows = {}
    for i, key in enumerate(ids, 1):
        f = feat[key]
        row = dict(
            key=key,
            word=meta[key]["word"],
            box=meta[key]["box"],
            hump=round(f["hump"], 6),
        )
        if key not in bank:
            assert meta[key]["photo"] not in {meta[k]["photo"] for k in bank}
            row.update({k: round(v, 6) for k, v in nearest(key, bank, feat).items()})
        rows[f"{i:02}"] = row
    pairs = {
        a + "/" + b: {k: round(v, 6) for k, v in distance(feat[a], feat[b]).items()}
        for a, b in combinations(sorted(c.TARGETS), 2)
    }
    return dict(cards=rows, distances=pairs)


def analyze(folder):
    bases, meta = json.loads((folder / "index.json").read_text())
    with np.load(folder / "tiles.npz", allow_pickle=False) as f:
        feat = {k: features(f[k]) for k in sorted(f.files)}
    assert set(feat) == {k for k, m in meta.items() if m["status"] == "ok"}
    groups = transfer(bases, meta, feat)
    return dict(
        panel=panel(meta, feat),
        controls=len(bases),
        component_status=Counter(m["status"] for m in meta.values()),
        summary={name: summarize(g) for name, g in groups.items()},
        counts=groups,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    print(json.dumps(analyze(ap.parse_args().folder), sort_keys=True, indent=2))
