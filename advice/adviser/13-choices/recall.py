"""How often could a reader point to another occurrence of a missing spelling?"""

import json
from collections import Counter
from math import comb

from choices import copy_control, distance, shortlist
from compare import ROOT, folds_data, load, score


def chance(rows, n, word):
    """Expected coverage if n different rows are sampled uniformly."""
    m = len(rows)
    k = sum(word in s for s in rows)
    return 1 - comb(m - k, n) / comb(m, n)


def measure(rows, blocks):
    candidates = {}
    clean = set()
    systems = {}
    keys = {}
    for t, l, _ in rows:
        key = tuple(t["key"])
        if key in candidates:
            raise ValueError("repeated key")
        readings = [t["first"], t["strict"], t["best"], l["strict"], l["best"]]
        systems[key] = [score.words(s) for s in readings]
        candidates[key] = set().union(*systems[key])
        if score.words(l["strict"]) and "„ „" not in l["strict"]:
            clean.add(key)
        keys[key] = score.words(t["ref"])
    counts = {
        "all": Counter(),
        "length_at_least_six": Counter(),
        "long_nonempty_no_ditto": Counter(),
    }
    for key, ref in keys.items():
        local = [k for k in candidates if blocks[k[0]] == blocks[key[0]] and k != key]
        other = [s for k, s in candidates.items() if blocks[k[0]] != blocks[key[0]]]
        if len(local) > len(other):
            raise ValueError("not enough controls")
        before = set().union(*(candidates[k] for k in local if k < key))
        after = set().union(*(candidates[k] for k in local if k > key))
        hints = shortlist(key, systems, local)
        long = counts["long_nonempty_no_ditto"]
        if key in clean:
            long["shortlisted_types_summed_over_rows"] += len(hints)
            long["rows_with_hints"] += int(bool(hints))
            long["top1_within_20pct_offered"] += int(
                bool(hints) and hints[0][2] <= 0.20
            )
            old = systems[key][3]
            new = copy_control(old, hints)
            if new != old:
                cost, after_cost = distance(ref, old), distance(ref, new)
                long["control_replaced"] += 1
                long["control_better"] += int(cost > after_cost)
                long["control_worse"] += int(cost < after_cost)
                long["control_net_errors"] += after_cost - cost
        for word in ref:
            for group, c in counts.items():
                if group != "all" and len(word) < 6:
                    continue
                if group == "long_nonempty_no_ditto" and key not in clean:
                    continue
                c["reference"] += 1
                if word in candidates[key]:
                    continue
                c["missing_in_row"] += 1
                if group != "all":
                    rank = next(
                        (i for i, (w, _, _) in enumerate(hints, 1) if w == word), None
                    )
                    c["top1"] += int(rank == 1)
                    c["top1_within_20pct_hits"] += int(
                        rank == 1 and hints[0][2] <= 0.20
                    )
                    c["top5"] += int(rank is not None)
                    c["top5_only_later"] += int(rank is not None and word not in before)
                c["available_earlier"] += int(word in before)
                c["available_only_later"] += int(word in after and word not in before)
                c["available_in_passage"] += int(word in before or word in after)
                c["expected_elsewhere"] += chance(other, len(local), word)
                c["absent_in_fold"] += int(
                    word not in before
                    and word not in after
                    and not any(word in s for s in other)
                )
    return counts


def recall():
    blocks = {
        page: i
        for i, chunk in enumerate(load(ROOT / "config/folds.json")["chunks"])
        for page in chunk
    }
    folds = {i: measure(rows, blocks) for i, rows in folds_data()}
    total = {}
    for f in folds.values():
        for group, c in f.items():
            total.setdefault(group, Counter()).update(c)
    return {"total": total, "folds": folds}


if __name__ == "__main__":
    print(json.dumps(recall(), indent=2))
