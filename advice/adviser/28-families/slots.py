"""Price a new spelling by the frequency of that spelling change after similar stems."""

import argparse
import json
from collections import Counter, defaultdict

import numpy as np

from evaluate import archive, place, read
from families import best, edits, familiar, fit, unit


def opportunities(known):
    """Count potential and observed spelling changes. Use unique source types."""
    total = Counter()
    hits = Counter()
    for w in set(known):
        for v, (prefix, e) in edits(w).items():
            for n in range(3):
                key = e, (prefix[-n:] if n else "")
                total[key] += 1
                if v in known:
                    hits[key] += 1
    return total, hits


def rate(prefix, e, total, hits):
    p = 0.01
    for n in range(3):
        k = e, (prefix[-n:] if n else "")
        pseudo = 8 if n else 100
        p = (pseudo * p + hits[k]) / (pseudo + total[k])
    return p


def donor_prior(bank, level=2):
    if level != 2:
        raise ValueError("use two characters of history")
    a, b = opportunities(bank["by"])
    result = []
    for w in bank["novel"]:
        for s, e in bank["donors"][w]:
            p = rate(s[: len(s) - len(e[0])], e, a, b)
            result.extend([p] * len(bank["by"][s]))
    x = np.array(result)
    if len(x) != len(bank["idx"]):
        raise ValueError("incompatible donor counts")
    return x


def adjusted(q, bank, prior, a):
    x = bank["X"][bank["idx"]]
    if a:
        x = unit(x + a * bank["delta"][bank["sid"]])
    raw = unit(q) @ x.T
    raw += 0.02 * np.log(prior)
    return np.maximum.reduceat(raw, bank["starts"], axis=1)


def choices(fixed, novels, old_score, new_score):
    old = fixed[:5]
    new = novels[:5]
    yield "usual", old
    yield "always", old[:4] + new[:1]
    yield "protected", old[:4] + new[:1] if new_score[0] > old_score[4] else old
    all_items = list(zip(old_score[:5], old)) + list(zip(new_score[:5], new))
    yield "merged", [x for _, x in sorted(all_items, key=lambda t: (-t[0], t[1]))[:5]]


def trial(q, b, price, a):
    fs = familiar(q, b)
    ns = adjusted(q, b, price, a)
    F = best(fs, 5)
    N = best(ns, 20)
    for i in range(len(q)):
        familiar_words = b["vocab"][F[i]].tolist()
        novel_words = b["novel"][N[i]].tolist()
        selected = dict(choices(familiar_words, novel_words, fs[i, F[i]], ns[i, N[i]]))
        yield selected, novel_words, float(ns[i, N[i, 0]] - fs[i, F[i, 4]])


def summarize(records):
    out = {}
    for m in ["usual", "always", "protected", "merged"]:
        gained = [r for r in records if r[m] and not r["usual"]]
        lost = [r for r in records if r["usual"] and not r[m]]
        pages = Counter(r["page"] for r in gained)
        pages.subtract(r["page"] for r in lost)
        out[m] = {
            "hits": sum(r[m] for r in records),
            "gain": len(gained),
            "loss": len(lost),
            "pages_up": sum(p > 0 for p in pages.values()),
            "pages_down": sum(p < 0 for p in pages.values()),
        }
    out["new"] = [sum((r["rank"] or 999) <= k for r in records) for k in (1, 5, 20)]
    out["offered"] = sum(r["offered"] for r in records)
    return out


def evaluate(data):
    keys, w, x, groups = data
    outside, _ = archive(keys, w, groups)
    rows = defaultdict(list)
    for f in sorted(set(groups)):
        g = groups != f
        bank = fit(w[g], x[g])
        price = donor_prior(bank)
        ids = np.flatnonzero(~g)
        for label, a in [("plain", 0.0), ("forward", 0.5)]:
            for i, (selected, new, diff) in zip(
                ids, trial(x[ids], bank, price, a), strict=True
            ):
                rows[label].append(
                    dict(
                        key=keys[i].tolist(),
                        fold=int(f),
                        page=int(keys[i, 0]),
                        rank=place(w[i], new),
                        archive=outside.get(i, False),
                        offered=diff > 0,
                        **{k: bool(w[i] in choices) for k, choices in selected.items()},
                    )
                )

    def report(group):
        return {
            "all": summarize(group),
            "fold": {
                str(f): summarize([r for r in group if r["fold"] == f])
                for f in sorted(set(groups))
            },
            "archive_missing": summarize([r for r in group if r["archive"]]),
            "changed": [
                r["key"] + [int(r["protected"])]
                for r in group
                if r["usual"] != r["protected"]
            ],
        }

    return {k: report(v) for k, v in rows.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("search")
    parser.add_argument("extra")
    opt = parser.parse_args()
    print(json.dumps(evaluate(read(opt.search, opt.extra)), indent=2))
