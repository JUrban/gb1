"""Find unlabelled parallels. Rank only by automatic ink descriptors and positions."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "34-gaps"))
sys.path.insert(0, str(HERE.parent / "33-echoes"))
from echoes import starts
from experiment import ROOT, folds_data, keep
from parallels import gaps, load, objects

MODES = {
    # width, reverse the second side, minimum number of large corresponding marks
    "four": (4, False, 2),
    "any_four": (4, False, 0),
    "three": (3, False, 2),
    "reverse": (4, True, 2),
}


def samples():
    cfg = json.loads((ROOT / "config/folds.json").read_text())
    folds = {p: r["fold"] for r in cfg["folds"] for p in r["pages"]}
    if set(folds) & set(cfg["test_pages_excluded"]):
        raise ValueError("reserved pages")
    rows = []
    for fold, batch in folds_data():
        for rec, _, _ in batch:
            k = tuple(rec["key"])
            if folds[k[0]] != fold:
                raise ValueError("archive mismatch")
            if keep(k):
                rows.append(k)
    holes = gaps(folds)
    if len(set(rows)) != len(rows) or set(rows) & set(holes):
        raise ValueError("overlap")
    if (len(rows), len(holes)) != (532, 536):
        raise ValueError("check the address sets")
    return {"development": sorted(rows), "gaps": holes}


def large(keys):
    return (keys[:, 6] - keys[:, 4] >= 40) & (keys[:, 7] - keys[:, 5] >= 45)


def matrices(rows, flags, vectors, block=28):
    """Reuse all the cosines for a block, then collapse each line pair to its best window."""
    mats = {tag: np.full((len(rows), len(rows)), -np.inf) for tag in MODES}
    flat = np.array([i for seq in rows for i in seq], dtype=int)
    bank = vectors[flat]
    big = flags[flat]
    table = {n: starts(rows, n) for n in (3, 4)}
    for start in range(0, len(rows), block):
        part = rows[start : start + block]
        ids = np.array([i for seq in part for i in seq], dtype=int)
        sim = vectors[ids] @ bank.T
        both = flags[ids, None] & big[None, :]
        for tag, (n, rev, minimum) in MODES.items():
            a, ai, aa = starts(part, n)
            b, bi, bb = table[n]
            if not len(a) or not len(b):
                continue
            s = np.zeros((len(aa), len(bb)))
            count = np.zeros_like(s, dtype=np.uint8)
            for d in range(n):
                index = aa[:, None] + d, bb[None, :] + (n - 1 - d if rev else d)
                s += sim[index]
                count += both[index]
            s[count < minimum] = -np.inf
            s = np.maximum.reduceat(s, bi, axis=1)
            mats[tag][np.ix_(start + a, b)] = np.maximum.reduceat(s, ai, axis=0) / n
    return mats


def winner(left, right, flags, x, n, rev, minimum):
    """Recheck top matches directly and locate their leftmost starts on both pages."""
    best = -np.inf
    offsets = None
    for i in range(len(left) - n + 1):
        a = left[i : i + n]
        for j in range(len(right) - n + 1):
            b = right[j : j + n]
            if rev:
                b = b[::-1]
            if np.count_nonzero(flags[a] & flags[b]) < minimum:
                continue
            v = sum(x[u] @ x[t] for u, t in zip(a, b, strict=True)) / n
            if v > best:
                best = v
                offsets = i, j
    return best, offsets


def pick(addresses, s, limit):
    if list(addresses) != sorted(set(addresses)):
        raise ValueError("sort by page and row")
    p = np.array([a[0] for a in addresses])
    i, j = np.nonzero((p[:, None] < p[None, :]) & np.isfinite(s))
    order = np.argsort(-s[i, j], kind="stable")
    used = set()
    out = []
    for index in order:
        a, b = int(i[index]), int(j[index])
        if a in used or b in used:
            continue
        out.append((a, b))
        used.update((a, b))
        if len(out) == limit:
            break
    return len(i), out


def rank(addresses, keys, x):
    groups = objects(keys, addresses, 1)
    flags = large(keys)
    out = {"rows": len(addresses), "pages": len({k[0] for k in addresses})}
    for tag, s in matrices(groups, flags, x).items():
        total, chosen = pick(addresses, s, 20)
        pairs = []
        for i, j in chosen:
            value, (a, b) = winner(groups[i], groups[j], flags, x, *MODES[tag])
            if abs(s[i, j] - value) > 1e-8:
                raise ValueError("direct comparison differs")
            pairs.append([*addresses[i], a, *addresses[j], b, round(float(value), 8)])
        out[tag] = {"eligible_pairs": total, "top": pairs}
    return out


def render(result):
    # Short numeric lists are easier to compare on one line per pair.
    import re

    return re.sub(
        r"\[[\d.\s,]+\]",
        lambda m: " ".join(m[0].split()).replace("[ ", "[").replace(" ]", "]"),
        json.dumps(result, indent=2),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("inventory", type=Path)
    opt = p.parse_args()
    k, x = load(opt.inventory)
    print(render({tag: rank(addrs, k, x) for tag, addrs in samples().items()}))
