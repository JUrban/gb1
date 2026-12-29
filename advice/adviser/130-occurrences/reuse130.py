"""Trace H107 joins and try withholding conflicting claims in a second replay."""

import json
import re
from collections import Counter
from itertools import pairwise
from unittest.mock import patch

from rows130 import fc, gaps, originals, replay

# isort: split
import arbiter

JOINED = "of the divided: joined with what stands next to the formula"


def collisions(spans):
    use = Counter(key for span in spans for key in span)
    return {key for key in use if use[key] > 1}


def compare(a, b, mode="normal", blocked=None):
    """Collect (reader,token offset) for the signs of every accepted join.
    In 'dry' mode return no matches so all queries see the initial free set.
    'guard' mode refuses every span touching any contested occurrence."""
    original = fc.joined
    seen = []

    def traced(tokens, i, *args, **kw):
        hit = original(tokens, i, *args, **kw)
        if not hit:
            return None
        who = 0 if tokens is a else 1
        span = frozenset((who, u) for u in hit if fc.symbols(tokens[u]["text"]))
        if mode == "guard" and span & blocked:
            return None
        seen.append(span)
        return None if mode == "dry" else hit

    with patch.object(fc, "joined", traced):
        cnt, extra = fc.compare(a, b, "leaf")
    if mode != "dry" and cnt[JOINED] != len(seen):
        raise ValueError("unexpected join count")
    all_same = not extra and all(t["second"]["same"] for t in a if "second" in t)
    return seen, all_same


def audit(a, b):
    actual, all_same = compare(a, b)
    dry, _ = compare(a, b, "dry")
    blocked = collisions(dry)
    kept, safe = compare(a, b, "guard", blocked)
    if collisions(kept):
        raise ValueError("guard failed to exclude shared signs")
    return {
        "joins": len(actual),
        "reused": len(collisions(actual)),
        "contested": len(blocked),
        "kept": len(kept),
        "all_same": int(all_same),
        "guard_all_same": int(safe),
    }


def parts(x, y):
    """Longest shared nonempty proper end with a letter or number.
    Re-render only simple splits, retaining punctuation inside expressions."""
    left, right = fc.symbols(x), fc.symbols(y)
    length = next(
        (
            m
            for m in range(min(len(left), len(right)) - 1, 0, -1)
            if left[-m:] == right[:m] and any(t.isalnum() for t in right[:m])
        ),
        None,
    )
    if length is None:
        return None
    a, b = arbiter.signs(x), arbiter.signs(y)
    for k in range(1, min(len(a), len(b))):
        if a[-k:] != b[:k]:
            continue
        groups = [a[:-k], a[-k:], b[k:]]
        if any(
            not g or g[-1] in arbiter.NEEDS or g.count("{") != g.count("}")
            for g in groups
        ):
            continue
        rendered = tuple(arbiter.show(g) for g in groups)
        if tuple(map(fc.symbols, rendered)) == (
            left[:-length],
            right[:length],
            right[length:],
        ):
            return rendered
    return ()


def adjacent(tokens):
    live = [t for t in tokens if not t["struck"]]
    indices = [
        i
        for i, t in enumerate(live)
        if fc.FORMULA.fullmatch(t["text"]) and fc.symbols(t["text"])
    ]
    for i, j in pairwise(indices):
        if all(re.fullmatch("[,.;:]+", t["text"]) for t in live[i + 1 : j]):
            yield live[i]["text"], live[j]["text"]


def tok(k, text):
    return {"row": 1, "k": k, "struck": False, "cert": 90, "text": text}


def trials(x, y, pieces):
    start, middle, end = pieces
    for kind in ("marked", "plain", "insert"):
        m = middle
        if kind == "plain":
            m = m[1:-1]
            if not re.fullmatch("[a-zA-Z0-9()]+", m):
                continue
        for copies in (1, 2):
            whole = [tok(1, x), tok(4, y)]
            split = [
                tok(1, start),
                *[tok(None if kind == "insert" else 2 + i, m) for i in range(copies)],
                tok(4, end),
            ]

            def stream(ts):
                return tuple(s for t in ts for s in fc.symbols(t["text"]))

            u, v = stream(whole), stream(split)
            if (copies == 2) != (u == v) or len(u) - len(v) != (2 - copies) * len(
                fc.symbols(middle)
            ):
                raise ValueError("wrong number of copies")
            for order, (a, b) in enumerate(((whole, split), (split, whole))):
                yield (kind, copies, order), audit(a, b)


def run(source):
    counts = Counter()
    totals = Counter()
    controls = {}
    for _, _, _, a, b in replay(source(), counts):
        row = audit(a, b)
        totals.update(row)
        counts["rows_with_join"] += bool(row["joins"])
        counts["multiple_join_rows"] += row["joins"] > 1
        counts["rows_with_several_first_formulas"] += sum("second" in t for t in a) > 1
        counts["rows_with_several_second_formulas"] += (
            sum(len(g) for g in fc.formulas_by_row(b, "leaf").values()) > 1
        )
        for x, y in adjacent(a):
            counts["adjacent"] += 1
            p = parts(x, y)
            if p is None:
                continue
            counts["overlap"] += 1
            if not p:
                counts["unsafe_cut"] += 1
                continue
            counts["tested_pairs"] += 1
            for (kind, copies, rev), case in trials(x, y, p):
                key = f"{kind}/{copies}/" + ("split first" if rev else "whole first")
                controls.setdefault(key, Counter()).update(case | {"pairs": 1})
    return {"selection": counts, "natural": totals, "stress": controls}


def result():
    return {"1927": run(originals), "1929": run(gaps)}


if __name__ == "__main__":
    print(json.dumps(result(), indent=2, sort_keys=True))
