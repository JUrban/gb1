"""Offline speed and error comparison after both R9700 freezes on the same packet."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import io
import json
from pathlib import Path

import forward2
import forward2_gpu as short
import full2 as full
from forward2_gpu_eval import choices, difference, word_edits, sealed, decode, require


def verdict(brief, strict, a, b, t1, t2):
    for t in (t1, t2):
        require(type(t["elapsed_ns"]) is int and t["elapsed_ns"] > 0 and
                type(t["resumed"]) is bool and t["slots"] == 2, "Bad timing")
    measurable = not (t1["resumed"] or t2["resumed"])
    ratio = round(t2["elapsed_ns"]/t1["elapsed_ns"], 5) if measurable else None
    tests = dict(close=brief <= strict+5, gain=brief+15 <= 321,
                 volume=10*a["generated"] <= b["generated"],
                 speed=measurable and t1["elapsed_ns"]*4 <= t2["elapsed_ns"],
                 complete=a["failed"] == b["failed"] == 0)
    return dict(speed_ratio=ratio, criteria=tests, qualified=all(tests.values()))


def full_choices(pages, optical):
    selections, usage = {}, Counter()
    for p, page in pages.items():
        changes = {int(i): r["strict"] for i, r in page["rows"].items()}
        require(len(changes) == len(page["rows"]), "Repeated target")
        seen = set()
        for call in page["calls"]:
            attempts = call["attempts"]
            failed = call["status"] != "read"
            usage.update(requests=len(attempts), retries=len(attempts)-1, failed=int(failed))
            for a in attempts:
                usage.update(prompt=a["usage"]["prompt_tokens"], generated=a["usage"]["completion_tokens"])
            for i in call["targets"]:
                k = p, i
                require(i not in seen and k in optical and not (failed and i in changes), "Invalid response")
                seen.add(i)
                selections[k] = changes.get(i, optical[k])
        require(changes.keys() <= seen, "Unexpected correction")
    require(optical.keys() == selections.keys(), "Different targets")
    return selections, usage


def evaluate(packet, accelerated, comparator, data):
    for root in (accelerated, comparator):
        sealed(root, "frozen.json", "answers.sha256")
    with redirect_stdout(io.StringIO()):
        short.run(packet, accelerated, short.Client(True))
        pages = full.run(packet, comparator, full.Client(True))
    picked, small = choices(packet, accelerated)
    hashes = decode((packet/"sources.json").read_bytes())
    require(set(hashes) == {str(p) for p in forward2.PAGES}, "Different input packet")
    sizes = dict.fromkeys(forward2.PAGES, 0)
    optical, refs, targets = {}, {}, {}
    for p, rows, sha in forward2.sources(data):
        require(sha == hashes[str(p)] and forward2.prepared(p, rows).encode() ==
                (packet/f"pages/p{p:03d}.txt").read_bytes(), "Changed page")
        for r in rows:
            k = p, r["line"]
            optical[k] = (r.get("lm_text") or "").strip()
            if k in picked:
                targets[k] = optical[k]
            ref = (r.get("text") or "").strip()
            if ref and not r.get("approx"):
                refs[k] = ref
                sizes[p] += len(ref.split())
    require(targets.keys() == picked.keys(), "Unknown short targets")
    strict, big = full_choices(pages, targets)
    def score(answers):
        return {k: word_edits(v, answers.get(k, optical[k]))["total"] for k, v in refs.items()}
    baseline, a, b = score({}), score(picked), score(strict)
    require((len(sizes), sum(sizes.values()), len(a), sum(baseline.values()), len(picked),
             len(refs.keys() & picked.keys()), big["requests"]-big["retries"]) ==
            (25, 1093, 189, 321, 334, 162, 76), "Changed panel")
    timing = [decode((r/"wall.json").read_bytes()) for r in (accelerated, comparator)]
    brief, total = sum(a.values()), sum(b.values())
    return dict(rows=len(refs), tokens=sum(sizes.values()), targets=len(targets),
                short=brief, full=total, first=sum(baseline.values()),
                short_over_first=difference(baseline, a, sizes), full_over_first=difference(baseline, b, sizes),
                short_over_full=difference(b, a, sizes), short_cost=small, full_cost=big,
                short_timing=timing[0], full_timing=timing[1], **verdict(brief, total, small, big, *timing))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "accelerated", "comparator", "data"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, allow_nan=False))
