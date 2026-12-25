"""Follow-up to the five-per-row experiment. Reuse its private suggestions."""

import argparse
import json
from collections import Counter
from pathlib import Path

from bench import ROOT, folds_data, pool_of, read, summarize
from menus import support


def combine(text, ink, t):
    return list(dict.fromkeys(text[:t] + ink))[:5]


def controls(answers, freq):
    vote = support(answers)
    words = sorted(set(freq) - answers)
    common = sorted(words, key=lambda w: -freq[w])[:5]
    ranked = sorted(words, key=lambda w: (-vote[w], -freq[w]))
    return {
        "common": common,
        "known": ranked[:5],
        "known_supported": [w for w in ranked[:5] if vote[w]],
    }


def trial(records, data):
    _, w, _, g = data
    results = []
    for f, rows in folds_data():
        freq = Counter(w[g != f])
        for t, l, _ in rows:
            r = records[len(results)]
            if r["row"] != t["key"] or r["fold"] != f:
                raise ValueError("address mismatch")
            answers = pool_of(t, l)
            votes = support(answers)
            text = r["choices"]["text"]
            selections = controls(answers, freq)
            selections["supported"] = [s for s in text if votes[s]]
            for mode in ["auto", "swap"]:
                fixed = r["choices"][mode + "_known"]
                for i in range(6):
                    selections[mode + str(i)] = combine(text, fixed, i)
            results.append({**r, "choices": selections})
    if len(records) != len(results):
        raise ValueError("incomplete records")
    return results


def table(results):
    block = summarize(results)["metrics"]
    by_fold = [
        summarize([r for r in results if r["fold"] == f])["metrics"] for f in range(3)
    ]
    for key, row in block.items():
        row["fold_hits"] = [f[key]["hits"] for f in by_fold]
        row["visited"] = sum(bool(r["choices"][key]) for r in results)
    return block


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("search")
    p.add_argument("extra")
    p.add_argument("local", type=Path)
    opt = p.parse_args()
    if opt.local.resolve().is_relative_to(ROOT):
        raise ValueError("keep suggestions outside the checkout")
    print(
        json.dumps(
            table(
                trial(json.loads(opt.local.read_text()), read(opt.search, opt.extra))
            ),
            indent=2,
        )
    )
