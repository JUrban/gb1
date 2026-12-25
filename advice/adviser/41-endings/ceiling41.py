"""Optimistic reduction in word edit cost if one ending could be chosen perfectly."""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from marks41 import KITS, LETTERS, pairs

sys.path[:0] = [str(KITS / d) for d in ("13-choices", "33-echoes")]
from compare import oracle
from experiment import folds_data, keep, score


def possible(word, letters, allowed=None):
    alts = [word]
    if len(word) >= 3:
        for letter in letters:
            for base in (word, word[:-1]):
                pair = (base, base + letter)
                if (
                    len(base) >= 3
                    and pair[1] != "eins"
                    and word in pair
                    and (allowed is None or pair in allowed)
                ):
                    alts.append(pair[0] if word == pair[1] else pair[1])
    return [[s] for s in alts]


def cost(ref, hyp, letters="", allowed=None):
    return oracle(ref, [possible(w, letters, allowed) for w in hyp], infix=False)


def run(cache):
    with np.load(cache) as a:
        names = a["names"].tolist()
    available = {pair for c in LETTERS for pair in pairs(names, c)}
    selections = {"any": (LETTERS, None), "indexed": (LETTERS, available)}
    for l in LETTERS:
        selections[l] = (l, None)
        selections[l + "_indexed"] = (l, available)
    out = defaultdict(
        lambda: {
            "errors": 0,
            "saved": {k: 0 for k in selections},
            "benefiting_rows": {k: 0 for k in selections},
        }
    )
    row_ids = set()
    n = 0
    for fold, rows in folds_data():
        for r, last, _ in rows:
            key = tuple(r["key"])
            if not keep(key):
                continue
            if key in row_ids:
                raise ValueError("duplicate row")
            row_ids.add(key)
            ref = score.words(r["ref"])
            n += len(ref)
            for tag, text in (
                ("first", r["first"]),
                ("text", r["strict"]),
                ("text_best", r["best"]),
                ("image", last["strict"]),
                ("image_best", last["best"]),
            ):
                d = out[tag]
                hyp = score.words(text)
                old = cost(ref, hyp)
                d["errors"] += old
                if old == 0:
                    continue
                for label, (letters, allowed) in selections.items():
                    saved = old - cost(ref, hyp, letters, allowed)
                    if saved < 0:
                        raise ValueError("baseline absent from menu")
                    d["saved"][label] += saved
                    d["benefiting_rows"][label] += int(saved > 0)
    if len(row_ids) != 532:
        raise ValueError("changed evaluation archive")
    return {
        "rows": len(row_ids),
        "words": n,
        "pairs": len(available),
        "stages": dict(out),
    }


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("cache", type=Path)
    print(json.dumps(run(arg.parse_args().cache), indent=2))
