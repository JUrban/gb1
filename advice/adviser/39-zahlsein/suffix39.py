"""Apply the registered end thickness rule to automatically located comparison signs."""

import argparse
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from loops import ALL, CONTEXT, HERE, NUMBER, extract, manifest, mapping

sys.path.insert(0, str(HERE.parent / "33-echoes"))
import numpy as np
from experiment import inputs
from locations import boxes


def data(path):
    # The kit 16 archive has no test pages. Restore gallery pages excluded for the unrelated search on 59.
    folds, _, _ = inputs(path)
    drop = {a[:2] for a in ALL + CONTEXT + NUMBER} | {(22, 20)}
    named = defaultdict(dict)
    with np.load(path) as a:
        for (p, r, w), word in zip(
            a["keys"].tolist(), a["names"].tolist(), strict=True
        ):
            if p not in folds:
                raise ValueError("reserved page")
            if (p, r) not in drop:
                named[p, r][w] = word
    return named, boxes(named)


def select(available, keys, left, right, first):
    ids = []
    for i in available:
        _, _, _, c, x, y, u, v = map(int, keys[i])
        if left <= (x + u) / 2 < right and u - x >= 10 and (u - x) * (v - y) >= 250:
            ids.append((0 if first else -(u - x), x, c, i))
    if ids:
        return min(ids)[-1]


def collect(path, inventory):
    named, bounds = data(path)
    vocab = {w for words in named.values() for w in words.values()}
    common = sorted(
        w[:-1]
        for w in vocab
        if w.endswith("s") and w[:-1] in vocab and w not in {"eins", "eines"}
    )
    pairs = [(["ein", "sein"], "seinszeichen"), (["eine"], "eines")] + [
        ([w], w + "s") for w in common
    ]
    needed = {w for group, b in pairs for w in group + [b]}
    with np.load(inventory) as a:
        k = a["keys"]
    byline = defaultdict(list)
    for (p, r, c), i in mapping(k).items():
        byline[p, r].append(i)
    jobs = defaultdict(dict)
    missing = defaultdict(list)
    uses = []
    for (p, r), words in sorted(named.items()):
        for j, w in sorted(words.items()):
            if w not in needed:
                continue
            i = select(byline[p, r], k, *bounds[p, r][j], w == "seinszeichen")
            if i is None:
                missing[w].append([p, r, j])
                continue
            _, _, _, c, x, y, u, v = map(int, k[i])
            addr = p, r, c
            jobs[p][addr] = [x, y, u, v]
            uses.append((w, addr, j, u - x >= 2 * (v - y)))
    return pairs, jobs, uses, missing


def compare(low, high):
    contests = [(a, b) for p, a in low for q, b in high if p != q]
    return {
        "base": len(low),
        "extended": len(high),
        "pairs": len(contests),
        "auc": round(
            sum((a < b) + 0.5 * (a == b) for a, b in contests) / len(contests), 5
        )
        if contests
        else None,
        "true_positive": sum(b > 1.12 for q, b in high),
        "false_positive": sum(a > 1.12 for p, a in low),
    }


def run(gallery, inventory, workers):
    pairs, jobs, uses, missing = collect(gallery, inventory)
    index = {r["page"]: r for r in manifest()}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        vals = {
            key: v
            for d in pool.map(
                extract, [(index[p], job, None, True) for p, job in jobs.items()]
            )
            for key, v in d.items()
        }
    out = {"pages": len(jobs), "missing": dict(missing), "selected": len(uses)}
    for view in ("any", "wide"):
        items = defaultdict(list)
        for word, key, _, wide in uses:
            if view == "any" or wide:
                items[word].append((key[0], vals[key]["ratio"]))
        tests = {
            b: compare([r for w in group for r in items[w]], items[b])
            for group, b in pairs
        }
        rest = [
            r["auc"]
            for b, r in tests.items()
            if b not in ("eines", "seinszeichen") and r["auc"] is not None
        ]
        out[view] = {
            "other_pairs": len(rest),
            "other_auc": round(sum(rest) / len(rest), 5) if rest else None,
            "tests": tests,
        }
    out["key_examples"] = [
        {"key": [*key, j], "word": w, "wide": wide, "ratio": vals[key]["ratio"]}
        for w, key, j, wide in uses
        if w in ("sein", "ein", "seinszeichen", "eines")
    ]
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("gallery", type=Path)
    p.add_argument("inventory", type=Path)
    p.add_argument("--jobs", type=int, default=3)
    opt = p.parse_args()
    print(
        json.dumps(
            run(opt.gallery, opt.inventory, opt.jobs), indent=2, ensure_ascii=False
        )
    )
