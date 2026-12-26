"""What is still wrong within one word of a doubt? Counts only. No transcription output."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from source62 import HERE, load

sys.path.insert(0, str(HERE.parent / "56-reread"))
from checks import category, tally
from recovered import words


def costs(a, b):
    d = [list(range(len(b) + 1))]
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(d[-1][j] + 1, row[-1] + 1, d[-1][j - 1] + int(x != y)))
        d.append(row)
    return d


@dataclass
class Trace:
    missed: set
    mixed: set
    fixed: dict


def trace(a, b):
    """For each position in a, list exact-hit status across ALL least-cost paths to b."""
    d = costs(a, b)
    back = costs(a[::-1], b[::-1])
    best = d[-1][-1]
    missed, mixed, fixed = set(), set(), {}
    for i, x in enumerate(a):
        suffix = back[-2 - i][::-1]
        skip = any(c + 1 + t == best for c, t in zip(d[i], suffix, strict=True))
        exact = []
        for j, y in enumerate(b):
            if d[i][j] + (x != y) + suffix[j + 1] != best:
                continue
            if x == y:
                exact.append(j)
            else:
                skip = True
        if not exact:
            missed.add(i)
        elif skip:
            mixed.add(i)
        elif len(exact) == 1:
            fixed[i] = exact[0]
    return Trace(missed, mixed, fixed)


def carry(a, query, fixed):
    n = len(query)
    if not n:
        return "nonlexical", set()
    starts = [i for i in range(len(a) - n + 1) if a[i : i + n] == query]
    if len(starts) != 1:
        return ("absent" if not starts else "repeated"), set()
    dest = [fixed.get(k) for k in range(starts[0], starts[0] + n)]
    first = dest[0]
    if first is None or dest != list(range(first, first + n)):
        return "not_intact", set()
    return "intact", set(dest)


def place(row):
    """Define selection entirely from the readings and checks, before looking at the reference."""
    initial, strict, final = map(words, (row.initial, row.strict, row.final))
    fixed = trace(strict, final).fixed
    doubt, confirmed, links = set(), {}, Counter()
    for c in (row.reply or {}).get("checks", []):
        label = c["verdict"]
        if label not in ("confirmed", "unsure"):
            continue
        state, positions = carry(strict, words(c["word"]), fixed)
        links[label + "_" + state] += 1
        if label == "unsure" or c["sure"] < 85:
            doubt.update(positions)
        else:
            for i in positions:
                confirmed[i] = min(c["sure"], confirmed.get(i, 100))
    new = trace(final, strict).missed
    assert new.isdisjoint(doubt | set(confirmed))
    return (
        final,
        {
            "doubt": doubt,
            "new_ink": new,
            "both": doubt | new,
            "since_first": trace(final, initial).missed,
        },
        {i: sure for i, sure in confirmed.items() if i not in doubt},
        links,
    )


def expectation(pool, near, bad):
    if not pool:
        return Fraction(0)
    return Fraction(len(pool & near) * len(pool & bad), len(pool))


def count(n, flags, bad, mixed, fresh):
    """Equal-cost alternatives in exactly the same row. Match the provenance mix too."""
    pool = set(range(n)) - flags
    near = {j for i in flags for j in (i - 1, i + 1) if j in pool}
    far = pool - near
    out = Counter(
        rows=1,
        with_flag=int(bool(flags)),
        with_neighbour=int(bool(near)),
        contest=int(bool(near and far)),
        expected=expectation(pool, near, bad),
        matched=expectation(pool & fresh, near, bad)
        + expectation(pool - fresh, near, bad),
    )
    for name, index in (("flags", flags), ("next", near), ("further", far)):
        out[name] = len(index)
        out[name + "_bad"] = len(index & bad)
        out[name + "_mixed"] = len(index & mixed)
    return out


def numeric(d):
    return {
        k: round(float(v), 4) if isinstance(v, Fraction) else v for k, v in d.items()
    }


def report(rows):
    spans = {k: Counter() for k in ("confirmed", "confirmed90", "unsure")}
    classes = {
        k: Counter()
        for k in ("no_answer", "no_checks", "confirmed", "unsure", "proposal")
    }
    groups = defaultdict(Counter)
    folds = defaultdict(Counter)
    pages = defaultdict(Counter)
    links = Counter()
    status = defaultdict(Counter)
    for r in rows:
        final, selections, confirmed, counts = place(r)
        links.update(counts)
        ref = words(r.ref)
        grade = trace(final, ref)
        tally(classes[category(r.reply)], spans, r.ref, r.strict, r.final, r.reply)
        for label, flags in selections.items():
            c = count(
                len(final), flags, grade.missed, grade.mixed, selections["since_first"]
            )
            groups[label].update(c)
            if label == "both":
                folds[r.fold].update(c)
                pages[r.page].update(c)
        quiet = set(range(len(final))) - selections["both"] - set(confirmed)
        for k, ix in (("confirmed85", set(confirmed)), ("other", quiet)):
            status[k].update(
                tokens=len(ix), bad=len(ix & grade.missed), mixed=len(ix & grade.mixed)
            )
    whole = groups["both"]
    ranges = {}
    for base in ("expected", "matched"):
        gains = [
            whole["next_bad"] - whole[base] - v["next_bad"] + v[base]
            for v in pages.values()
        ]
        ranges[base] = [round(float(op(gains)), 4) for op in (min, max)]
    return {
        "spans": spans,
        "row_categories": classes,
        "carried": links,
        "outside_primary": status,
        "policies": {k: numeric(v) for k, v in groups.items()},
        "primary_folds": {k: numeric(v) for k, v in folds.items()},
        "scored_pages": len(pages),
        "omit_one_page_excess": ranges,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--qwen", type=Path, nargs=3, metavar=("ROOT", "BASE", "LEDGER"))
    args = ap.parse_args()
    data = report(load([p.resolve() for p in args.qwen] if args.qwen else None))
    if args.qwen:
        c = data["spans"]["confirmed"]
        assert (c["supported"], c["contradicted"], c["ambiguous"]) == (484, 181, 2)
        assert (
            sum(
                data["row_categories"][k]["after"]
                for k in ("confirmed", "no_checks", "no_answer")
            )
            == 540
        )
    print(json.dumps(data, sort_keys=True, indent=2))
