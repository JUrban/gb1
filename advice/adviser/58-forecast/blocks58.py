"""Compare all the pieces attached to the 31 H26b conflicts. No decisions required."""

import json
import re
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product

from forecast58 import DIR, HERE, candidates, files, gap, page, source, spans, sym


@lru_cache(None)
def raw(p, reader, minimum=0):
    folder = (r"(?:pilot|wave[12])/f\d+", r"third/t\d+")[reader]
    (f,) = [
        s
        for s in files()
        if re.fullmatch(rf"{DIR}/answers/{folder}/page{p:03}\.edits\.tsv", s)
    ]
    rows = defaultdict(list)
    for line in source(f).splitlines():
        if not line or line.startswith("#"):
            continue
        r, op, _, text, confidence, *_rest = line.split("\t")
        if op in ("formula", "insert") and int(confidence) >= minimum:
            rows[int(r[1:])].extend(spans(text))
    return rows


def stream(pieces):
    return tuple(t for part in pieces for t in sym(part))


def challenges():
    fixed = json.loads((HERE / "forecasts.json").read_text())["forecasts"]
    predictions = {tuple(f["id"]): f["prediction"] for f in fixed}
    records = defaultdict(list)
    for k, ids, (a, b, c) in candidates():
        if b and sym(a) != sym(b) == sym(c):
            p, r, _ = k
            (idx,) = ids
            assert sym(page(p)[r][idx - 1]) == sym(a)
            assert "~~" not in gap(p)["rows"][f"{r:02}"]["text"]
            records[p, r].append((idx - 1, b, predictions.pop(k)))
    assert not predictions
    return records


def window(p, start, end, records, minimum=0):
    before, after, local, second, third = [], [], [], [], []
    changes = 0
    for r in range(start, end + 1):
        printed = page(p)[r]
        swapped = printed.copy()
        picks = printed.copy()
        for i, alt, forecast in records.get((p, r), []):
            swapped[i] = alt
            if forecast == "rival":
                picks[i] = alt
            changes += 1
        before.extend(printed)
        after.extend(swapped)
        local.extend(picks)
        second.extend(raw(p, 0, minimum).get(r, []))
        third.extend(raw(p, 1, minimum).get(r, []))
    a, b, c = map(stream, (before, second, third))
    same = a == b == c
    return {
        "page": p,
        "rows": [start, end],
        "places": changes,
        "same": same,
        "second_equals_third": b == c,
        "lengths": list(map(len, (a, b, c))),
        "same_counts": Counter(a) == Counter(b) == Counter(c),
        "swap_all": stream(after) != a,
        "swap_predicted": stream(local) != a,
    }


def group(records):
    """First look within a row. Only use a unique matching neighbouring pair."""
    exact = []
    others = []
    consumed = set()
    for p, r in sorted(records):
        if (p, r) in consumed:
            continue
        single = window(p, r, r, records)
        if single["same"]:
            exact.append(single)
            consumed.add((p, r))
            continue
        pairs = []
        for s in (r - 1, r + 1):
            if f"{s:02}" not in gap(p)["rows"]:
                continue
            pair = window(p, min(r, s), max(r, s), records)
            if pair["same"]:
                pairs.append(pair)
        if pairs:
            (pair,) = pairs
            assert all((p, i) not in consumed for i in pair["rows"])
            consumed.update((p, i) for i in pair["rows"])
            exact.append(pair)
        else:
            others.append(single)
            consumed.add((p, r))
    assert sum(b["places"] for b in exact + others) == sum(map(len, records.values()))
    return exact, others


def subsets(block, records):
    p = block["page"]
    start, end = block["rows"]
    rows = range(start, end + 1)
    before = {(r, j): v for r in rows for j, v in enumerate(page(p)[r])}
    choices = {(r, j): v for r in rows for j, v, _ in records.get((p, r), [])}
    assert len(choices) == block["places"]
    ref = stream(before.values())
    for mask in product([0, 1], repeat=len(choices)):
        swapped = before.copy()
        for (k, v), change in zip(choices.items(), mask, strict=True):
            if change:
                swapped[k] = v
        yield mask, stream(swapped.values()) == ref


def barbara():
    """S, M, P membership of one possible counterexample to S subset P."""
    failures = {"both": [], "upper_only": [], "lower_only": []}
    for s, m, p in product(range(2), repeat=3):
        upper = not (m and not p)
        lower = not (s and not m)
        if s and not p:
            for k, allowed in zip(
                failures, (upper and lower, upper, lower), strict=True
            ):
                if allowed:
                    failures[k].append([s, m, p])
    return failures


def quantified():
    counts = Counter(
        total=0, subset=0, universal=0, existential=0, all_to_some=0, some_to_all=0
    )
    for n in range(1, 5):
        full = (1 << n) - 1
        for a, b in product(range(1 << n), repeat=2):
            counts["total"] += 1
            if a & ~b:
                continue
            counts["subset"] += 1
            counts["universal"] += a == full and b != full
            counts["existential"] += bool(a) and not b
            counts["all_to_some"] += a == full and not b
            counts["some_to_all"] += bool(a) and b != full
    return counts


def report():
    records = challenges()
    exact, others = group(records)
    for block in exact:
        block["same_filter_60"] = window(
            block["page"], *block["rows"], records, minimum=60
        )["same"]
        block["preserving_masks"] = [
            "".join(map(str, m)) for m, ok in subsets(block, records) if ok
        ]
    extra = [window(p, r, r + 1, records) for p, r in ((39, 17), (42, 12))]
    return {
        "exact": exact,
        "other_rows": others,
        "other_joins_for_inspection": extra,
        "cases": {
            "total": sum(map(len, records.values())),
            "rows": len(records),
            "same_row": sum(x["places"] for x in exact if x["rows"][0] == x["rows"][1]),
            "adjacent": sum(x["places"] for x in exact if x["rows"][0] != x["rows"][1]),
            "exact_blocks": len(exact),
            "exact_places_filter_60": sum(
                x["places"] for x in exact if x["same_filter_60"]
            ),
            "nonempty_subsets": sum(2 ** x["places"] - 1 for x in exact),
            "preserving_nonempty_subsets": sum(
                len(x["preserving_masks"]) - 1 for x in exact
            ),
            "blocks_altered_by_all_swaps": sum(x["swap_all"] for x in exact),
            "blocks_altered_by_predicted_swaps": sum(
                x["swap_predicted"] for x in exact
            ),
        },
        "barbara_failures_SMP": barbara(),
        "quantified_failures_given_subset": quantified(),
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
