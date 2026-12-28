"""Score the fixed masked positions against agreement. Keep all guesses local."""

import json
import sys
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import predict118 as p

DIGEST = "305c3784ae285329b28e799e00bd1bd3f73be12e71d0874c8b2cddb86aeaf788"


def key(item, k=0):
    return item.seq[item.args[k].pos]


def score(pairs):
    result = [0, 0, 0]
    for truth, guess in pairs:
        result[2 if guess is None else int(guess != truth)] += 1
    return result


def rotated(items, vote):
    right = Fraction()
    available = 0
    for t in items:
        donors = [vote[u] for u in items if u.photo != t.photo]
        if donors:
            right += Fraction(donors.count(key(t)), len(donors))
            available += 1
    return {"expected_hits": round(float(right), 3), "covered": available}


def subset(items, keep, pred, mode):
    kept = [t for t in items if pred[t][0][keep]]
    wrong = [t for t in kept if key(t) != pred[t][0][keep]]
    return {
        "n": len(kept),
        "rows": len({(t.leaf, t.row) for t in kept}),
        "photos": len({t.photo for t in kept}),
        "distinct_keys": len({key(t) for t in kept}),
        "distinct_guesses": len({pred[t][0][keep] for t in kept}),
        "miss_rows": len({(t.leaf, t.row) for t in wrong}),
        "miss_photos": len({t.photo for t in wrong}),
        "agreement": score((key(t), pred[t][0][keep]) for t in kept),
        "outside_mode": score((key(t), mode[t.photo]) for t in kept),
        "outside_rotation": rotated(kept, {t: pred[t][0][keep] for t in kept}),
        "controls": {
            rule: score((key(t), pred[t][0][rule]) for t in kept)
            for rule in ("left_mode", "right_mode", "right_two", "first_other")
        },
    }


def panel(items, pred):
    mode = {
        photo: p.mode(key(u) for u in items if u.photo != photo)
        for photo in {t.photo for t in items}
    }
    masks = [(t, k) for t in items for k in range(len(t.args))]
    records = {
        "slot_formulas": len(items),
        "slots": len(masks),
        "counts_by_slots": Counter(len(t.args) for t in items),
        "first": {
            rule: score((key(t), pred[t][0][rule]) for t in items)
            for rule in sorted(pred[items[0]][0])
        },
        "other_masks_including_first": {},
        "comparisons": {
            name: subset(items, name, pred, mode)
            for name in ("two", "diverse", "one", "first_other")
        },
    }
    for rule in ("two", "diverse"):
        failed = [
            (t, k)
            for t, k in masks
            if pred[t][k][rule] and pred[t][k][rule] != key(t, k)
        ]
        records["other_masks_including_first"][rule] = {
            "agreement": score((key(t, k), pred[t][k][rule]) for t, k in masks),
            "failed_formulas": len({t for t, _ in failed}),
            "failed_photos": len({t.photo for t, _ in failed}),
        }
    return records


def report(data):
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("prediction digest changed")
    out = {}
    for book, rows in json.loads(data).items():
        items = p.sample(book)
        pred = {}
        for t, (address, guesses) in zip(items, rows, strict=True):
            if tuple(address) != t.address or len(guesses) != len(t.args):
                raise ValueError("prediction address changed")
            pred[t] = guesses
        out[book] = {
            "full": panel(items, pred),
            "unique": panel(p.dedup(items), pred),
        }
    return out


if __name__ == "__main__":
    print(json.dumps(report(Path(sys.argv[1]).read_bytes()), indent=2, sort_keys=True))
