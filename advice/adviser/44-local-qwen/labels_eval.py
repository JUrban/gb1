"""Measure word changes, selected encodings and wall time only after both sealed replays."""
from argparse import ArgumentParser
from collections import Counter
import json
from math import isfinite
from pathlib import Path

from compact_labels import compress, forward2
from labels_reader import ARM, run
from no_default_eval import collect, summarize, decode, require


def rule(first, forward, usage, clock):
    sec = clock["seconds"]
    require(type(sec) in (float, int) and isfinite(sec) and sec > 0 and type(clock["resumed"]) is bool,
            "Invalid wall time")
    return (first["saved"] >= 15 and forward["errors"] <= 302 and
            100*usage["prompt"] <= 85*80953 and not usage["failed"] and
            not clock["resumed"] and sec <= 1879.56)


def choices(job, page, out):
    forms = compress(job)[3]
    if page["status"] != "read":
        return {int(i): "fallback" for i in forms}
    call, = page["calls"]
    request = out/ARM/"requests"/(call["sha256"]+".json")
    picks = decode(request.read_bytes())["answer"]
    require(picks.keys() == forms.keys(), "Different targets")
    return {int(k): "replacement" if opts[picks[k]] else "literal" for k, opts in forms.items()}


def evaluate(packet, prior, out, data):
    rows, usage, pages = collect(packet, prior, out, data, run)
    report = summarize(rows, usage)
    kinds = {(p, i): form for p, page in pages.items()
             for i, form in choices(forward2.design(packet, p), page, out).items()}
    report["all_targets"] = Counter(kinds.values())
    report["different_from_forward"] = Counter(kinds[r["address"]] for r in rows if r["move"] not in ("same", "fixed"))
    require(sum(report["all_targets"].values()) == 334 and
            sum(report["different_from_forward"].values()) == 334-report["movement"]["same"]["targets"],
            "Unmatched rows")
    clock = decode((out/"wall.json").read_bytes())
    report["advance"] = rule(report["vs_first"], report["vs_forward"], usage, clock)
    report["clock"] = clock
    return report


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "prior", "out", "data"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, sort_keys=True))
