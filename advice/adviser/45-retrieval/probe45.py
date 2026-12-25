"""CPU control for the two gallery experiments. Output contains aggregate scores only."""

import argparse
import json
import sys
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from math import log
from pathlib import Path

import numpy as np

KITS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KITS / kit) for kit in ("02-comparator", "44-local-qwen")]
import abstain
import gallery_match as gm
from gallery_score import point, vector
from sheets import SKIP, features


def digest(obj):
    return sha256(
        json.dumps(obj, separators=(",", ":"), sort_keys=True).encode()
    ).hexdigest()


def fixed(im):
    x = np.concatenate(features(255 - np.asarray(im))[:3]) / np.sqrt(3.0)
    if not np.isclose(x @ x, 1):
        raise ValueError("bad vector")
    return x


def fingerprint(gallery, groups):
    records = []
    for group in groups:
        for pair in group:
            for name in pair:
                im = gm.crop(gallery, name)
                records.append([im.size, sha256(im.tobytes()).hexdigest()])
    return {"assignments": digest(groups), "pixels": digest(records)}


def setup(gallery):
    if gm.BANNED != SKIP or SKIP != {25, 30, 45, 53, 64, 85, 89, 91, 113, 118}:
        raise ValueError("unexpected exclusions")
    pairs = gm.pairs(gallery)
    triples = abstain.groups(gallery)
    labels = {
        name: w
        for w, names in gm.decode((gallery / "index.json").read_bytes()).items()
        for name in names
    }
    seen = set()
    for block in pairs + triples:
        if len({gm.page(f) for pair in block for f in pair}) != 2 * len(block):
            raise ValueError("page overlap within group")
        for a, b in block:
            if labels[a] != labels[b] or labels[a] in seen:
                raise ValueError("duplicated or mismatched spelling")
            seen.add(labels[a])
    if (len(pairs), len(triples), len(seen)) != (128, 48, 400):
        raise ValueError("design changed")
    return pairs, triples


def metrics(gallery):
    @lru_cache(None)
    def vectors(name, clip=False):
        im = gm.crop(gallery, name)
        if clip:
            im = im.crop((0, 0, im.width - round(im.width / 8), im.height))
        return im.width, vector(im), fixed(im)

    @lru_cache(None)
    def score(query, exemplar, clip=False):
        a, p, x = vectors(query, clip)
        b, q, y = vectors(exemplar)
        return (-abs(log(a / b)), float(p @ q), float(x @ y))

    return score, lambda key: vectors(key)[0]


def closed(pairs, score):
    data = []
    for group in pairs:
        for i, (a, q) in enumerate(group):
            same = score(q, a)
            other = score(q, group[1 - i][0])
            data.append((same, other))
    correct = np.array(
        [[point(a, b) for a, b in zip(s, o, strict=True)] for s, o in data]
    )
    diff = (correct[:, 2] - correct[:, 1]).reshape(-1, 2).sum(1)
    wrong = sorted((o[2] for s, o in data), reverse=True)
    threshold = wrong[6]
    return {
        "probes": len(data),
        "width": correct[:, 0].sum().item(),
        "pixels": correct[:, 1].sum().item(),
        "fixed3": correct[:, 2].sum().item(),
        "fixed3_over_pixels_by_pair": {
            "win": int((diff > 0).sum()),
            "loss": int((diff < 0).sum()),
            "tie": int((diff == 0).sum()),
        },
        "threshold": round(threshold, 8),
        "distractors_over": sum(x > threshold for x in wrong),
        "correct_over": sum(s[2] > threshold for s, o in data),
    }, threshold


def outcome(pos, neg1, neg2, cut):
    """Only neg1 competes with the true answer in the present condition."""

    def choose(a, b, positive):
        if a == b or max(a, b) <= cut:
            return "abstain"
        return "right" if positive and a > b else "wrong"

    return choose(pos, neg1, True), choose(neg1, neg2, False)


def under_limit(n):
    return (
        n["absent_wrong"] <= 7 and n["present_right"] >= 100 and n["present_wrong"] <= 7
    )


def tally(rows, cut):
    c = Counter(
        present_right=0,
        present_wrong=0,
        present_abstain=0,
        absent_wrong=0,
        absent_abstain=0,
    )
    for row in rows:
        p, a = outcome(*row, cut)
        c["present_" + p] += 1
        c["absent_" + a] += 1
    result = dict(probes=len(rows), **c)
    if len(rows) == 144:
        result["passes"] = under_limit(c)
    return result


def best_possible(rows):
    # For a strict > comparison the minimum admissible cutoff is the eighth
    # largest wrong winner, separately under each of the two error constraints.
    present = [b for a, b, c in rows if b > a]
    absent = [max(b, c) for a, b, c in rows if b != c]

    def floor(scores):
        return sorted(scores, reverse=True)[7] if len(scores) > 7 else -2.0

    return tally(rows, max(floor(present), floor(absent)))


def triple_rows(triples, score, clip):
    rows = []
    for block in triples:
        for i, (a, q) in enumerate(block):
            rows.append(
                tuple(score(q, block[(i + j) % 3][0], clip)[2] for j in range(3))
            )
    return rows


def alternatives(query, correct, all_names, width):
    used = {gm.page(query), gm.page(correct)}
    w = width(correct)
    return [
        a
        for a in all_names
        if gm.page(a) not in used and 4 * max(width(a), w) <= 5 * min(width(a), w)
    ]


def pick(order):
    if not order:
        return None
    first = order[0]
    second = next((x for x in order if gm.page(x) != gm.page(first)), None)
    return (first, second) if second else None


def paired(base, variant, cut):
    counts = Counter(added=0, removed=0, both=0, neither=0)
    for one, two in zip(base, variant, strict=True):
        a = outcome(*one, cut)[1] == "wrong"
        b = outcome(*two, cut)[1] == "wrong"
        counts[
            ("both" if a else "added") if b else ("removed" if a else "neither")
        ] += 1
    return dict(counts)


def stress(triples, score, width, cut):
    examples = [a for group in triples for a, q in group]
    trials = {k: [] for k in ["shuffled", "pixels", "fixed3"]}
    sizes = []
    for block in triples:
        for a, q in block:
            pool = alternatives(q, a, examples, width)
            shuffled = sorted(pool, key=lambda e: digest(["45", q, e]))
            sizes.append(len(pool))
            if not pick(shuffled):
                continue
            for name, k in [("shuffled", None), ("pixels", 1), ("fixed3", 2)]:
                order = (
                    shuffled
                    if k is None
                    else sorted(shuffled, key=lambda e: -score(q, e)[k])
                )
                b, c = pick(order)
                trials[name].append(tuple(score(q, e)[2] for e in (a, b, c)))
    return {
        "eligible": len(trials["shuffled"]),
        "pool_min": min(sizes),
        "pool_median": float(np.median(sizes)),
        "pool_max": max(sizes),
        "counts": {key: tally(rows, cut) for key, rows in trials.items()},
        "changes_vs_shuffle": {
            key: paired(trials["shuffled"], rows, cut)
            for key, rows in trials.items()
            if key != "shuffled"
        },
    }


def run(gallery):
    pairs, triples = setup(gallery)
    prints = {
        name: fingerprint(gallery, groups)
        for name, groups in [("pairs", pairs), ("triples", triples)]
    }
    score, width = metrics(gallery)
    binary, cut = closed(pairs, score)
    open_rows = {
        k: triple_rows(triples, score, clip)
        for k, clip in [("intact", False), ("clipped", True)]
    }
    return {
        "fingerprints": prints,
        "binary": binary,
        "triples": {k: tally(rows, cut) for k, rows in open_rows.items()},
        "hindsight_limit": {k: best_possible(rows) for k, rows in open_rows.items()},
        "retrieval": stress(triples, score, width, cut),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("gallery", type=Path)
    args = ap.parse_args()
    print(json.dumps(run(args.gallery), indent=2, allow_nan=False))
