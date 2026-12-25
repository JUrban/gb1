"""Flag likely grammatical expansions. Never change any files or print reference text."""

import argparse
import json
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

from endings import variants
from transfer import ROOT, distance, folds_data, load, score

from compare import read  # isort: skip

PREP = {"bei", "mit", "nach", "von", "zu", "aus", "seit", "zwischen"}


def delta(first, text):
    """Emit positions, original spelling, and a flag from these two strings alone."""
    for tag, i, j, k, l in SequenceMatcher(
        None, first, text, autojunk=False
    ).get_opcodes():
        if tag == "replace" and j - i == l - k:
            for offset in range(j - i):
                x, y = first[i + offset], text[k + offset]
                if y in variants(x):
                    q = k + offset
                    flag = (
                        q > 0
                        and text[q - 1] in PREP
                        and x.endswith("e")
                        and y == x + "n"
                    )
                    yield q, x, flag


def measure(rows, ref, infix=False):
    first = []
    hyp = []
    positions = []
    for a, b in rows:
        positions.extend((len(hyp) + p, c, flag) for p, c, flag in delta(a, b))
        first.extend(a)
        hyp.extend(b)

    def cost(h):
        return score.infix(ref, h)[0] if infix else distance(h, ref)

    out = Counter(n=len(ref), first=cost(first), text=cost(hyp))
    for group in ("all", "prep", "rest"):
        trial = hyp.copy()
        for p, c, flag in positions:
            if group != "all" and flag != (group == "prep"):
                continue
            single = hyp.copy()
            trial[p] = single[p] = c
            out[group + "_changes"] += 1
            d = cost(single) - out["text"]
            out[group + "_" + {1: "better", -1: "worse", 0: "same"}[d]] += 1
        out[group + "_net"] = cost(trial) - out["text"]
    return out


def archive():
    result = {}
    for f, records in folds_data():
        for i, name in enumerate(("text", "look", "sonnet")):
            if f == 2 and i == 2:
                continue
            counts = Counter()
            for row in records:
                a, r, b = (
                    score.words(row[i][key]) for key in ("first", "ref", "strict")
                )
                counts.update(measure([(a, b)], r))
            result.setdefault(name, {})[f] = counts
    for series in result.values():
        totals = Counter()
        for counts in series.values():
            totals.update(counts)
        series["total"] = totals
    return result


def early(before, after, reference, sub):
    mapping = load(ROOT / "annotations/ms1927/mapping.json")["pages"]
    names = {}
    for n, p in mapping.items():
        if p is not None and 1 <= p <= 11:
            if p in names:
                raise ValueError("ambiguous page")
            names[p] = n
    refs = {s["page"]: score.words(s["text"]) for s in load(reference)}
    res = {}
    totals = Counter()
    for block in (1, 2, 3, 4, 6, 7, 8, 9, 10):
        rows = []
        for p in [block, block + 1] if block in (4, 10) else [block]:
            a = read(before, "readings", names[p])
            b = read(after, sub, names[p])
            if a.keys() != b.keys():
                raise ValueError("different row indices")
            rows.extend((score.words(a[i]), score.words(b[i])) for i in a)
        res[block] = measure(rows, refs[block], True)
        totals.update(res[block])
    # def872a removed two heading tokens from block 1. Keep each version's scores together.
    if (totals["n"], totals["first"], totals["text"]) not in (
        (2207, 830, 600),
        (2209, 832, 602),
    ):
        raise ValueError("use the frozen C -> strict text chain only")
    return {**res, "total": totals}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--early", nargs=3, type=Path, metavar=("BEFORE", "AFTER", "REFERENCE")
    )
    ap.add_argument("--sub", default="readings_corrected")
    args = ap.parse_args()
    print(
        json.dumps(early(*args.early, args.sub) if args.early else archive(), indent=2)
    )
