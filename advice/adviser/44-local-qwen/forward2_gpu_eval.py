"""Reproduce the CPU and GPU decisions from separate caches and score the fixed comparison."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys

import forward2 as cpu
import forward2_gpu as gpu
from forward2_eval import checked_page
from selective_choice import sealed, decode, require
from selective1_eval import difference
from score import word_edits

CPU_NS = 2_088_400_000_000


def endpoints(same, n, errors, failures, wall):
    require(type(wall["elapsed_ns"]) is int and wall["elapsed_ns"] > 0 and
            type(wall["resumed"]) is bool and wall["slots"] == 2, "wrong timing")
    return (n > 0 and 100*same >= 95*n and errors <= 302 and failures == 0
            and not wall["resumed"] and wall["elapsed_ns"]*3 <= CPU_NS)


def agreement(first, a, b):
    require(set(first) == set(a) == set(b), "unpaired outputs")
    c = Counter()
    for k, s in first.items():
        c.update(targets=1, same=int(a[k] == b[k]), cpu_only=int(a[k] != s == b[k]),
                 gpu_only=int(a[k] == s != b[k]), different_switches=int(len({s, a[k], b[k]}) == 3))
    require(sum(c[k] for k in ("same", "cpu_only", "gpu_only", "different_switches")) == len(first),
            "unaccounted choice")
    return dict(c)


def choices(packet, root):
    selected, usage = {}, Counter()
    for p in cpu.PAGES:
        rec, counts = checked_page(packet, root, p)
        usage.update(counts)
        for i, (n, variants) in rec.items():
            selected[p, i] = variants[n]
    return selected, usage


def evaluate(packet, original, accelerated, data):
    for root in (original, accelerated):
        sealed(root, "frozen.json", "answers.sha256")
    with redirect_stdout(sys.stderr):
        cpu.run(packet, original, cpu.choice.Client(True))
        gpu.run(packet, accelerated, gpu.Client(True))
    a, old_cost = choices(packet, original)
    b, new_cost = choices(packet, accelerated)
    hashes = decode((packet/"sources.json").read_bytes())
    wall = decode((accelerated/"wall.json").read_bytes())
    sizes = dict.fromkeys(cpu.PAGES, 0)
    first, optical, old, new = {}, {}, {}, {}
    for p, rows, sha in cpu.sources(data):
        require(sha == hashes[str(p)] and cpu.prepared(p, rows).encode() ==
                (packet/f"pages/p{p:03d}.txt").read_bytes(), "changed source")
        for r in rows:
            k = p, r["line"]
            s = (r.get("lm_text") or "").strip()
            if k in a:
                first[k] = s
            ref = (r.get("text") or "").strip()
            if not ref or r.get("approx"):
                continue
            sizes[p] += len(ref.split())
            optical[k], old[k], new[k] = (word_edits(ref, t)["total"] for t in (s, a.get(k, s), b.get(k, s)))
    all_targets = agreement(first, a, b)
    def clean(table):
        return {k: v for k, v in table.items() if k in old}
    scored = agreement(clean(first), clean(a), clean(b))
    require((len(sizes), sum(sizes.values()), len(old), sum(optical.values()), sum(old.values()),
             all_targets["targets"], scored["targets"]) == (25,1093,189,321,299,334,162), "changed CPU panel")
    require(old_cost == dict(requests=25, failed=0, retries=0, prompt=80953, generated=2563),
            "changed CPU cost")
    errors = sum(new.values())
    passed = endpoints(all_targets["same"], len(a), errors, new_cost["failed"], wall)
    return dict(pages=len(sizes), scored=len(old), tokens=sum(sizes.values()), first=sum(optical.values()),
                cpu=sum(old.values()), gpu=errors, all_targets=all_targets, scored_targets=scored,
                gpu_over_cpu=difference(old, new, sizes), gpu_over_first=difference(optical, new, sizes),
                cpu_usage=old_cost, gpu_usage=new_cost, cpu_seconds=CPU_NS/10**9,
                gpu_seconds=round(wall["elapsed_ns"]/10**9, 6), resumed=wall["resumed"],
                speed_ratio=None if wall["resumed"] else round(CPU_NS/wall["elapsed_ns"], 4),
                qualified=passed)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "original", "accelerated", "data"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, allow_nan=False))
