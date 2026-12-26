"""One offline evaluation after both orders, all four ranks and all strict replies are sealed."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
import json
from pathlib import Path
import sys

import selective1 as short
import selective1_full as full
from selective_choice import sealed, CONTROLS, require, decode
from selective_eval import total
from summary import compare
from score import word_edits
from page_bootstrap import bootstrap


def endpoints(result, baseline):
    methods = result["methods"]
    trial = methods["order_changes"]["errors"]
    return (result["qualified"] and trial+10 <= baseline and
            trial+2 <= min(methods[control]["errors"] for control in CONTROLS))


def difference(before, after, sizes):
    d = compare(before, after)
    delta = Counter()
    for k in before:
        delta[k[0]] += before[k]-after[k]
    require(set(delta) <= set(sizes) and sum(sizes.values()) > 0, "missing page denominators")
    gains = [delta[p] for p in sizes]
    weights = list(sizes.values())
    ci, redraws = bootstrap(gains, weights)
    return dict(**d, better_pages=sum(n > 0 for n in gains), worse_pages=sum(n < 0 for n in gains),
                tied_pages=gains.count(0)-weights.count(0), unscored_pages=weights.count(0),
                empty_resamples=redraws, saved_points=round(100*d["saved"]/sum(sizes.values()), 4),
                ci95=[round(v, 4) for v in ci])


def costs(g, call):
    require(call["targets"] == g["targets"] and call["tag"] == g["tag"], "group changed")
    attempts = call["attempts"]
    require(1 <= len(attempts) <= 2 and (len(attempts) == 1 or attempts[0]["reason"] == "length"),
            "unexpected retry")
    return Counter(generated=sum(a["usage"]["completion_tokens"] for a in attempts),
                   prompt=sum(a["usage"]["prompt_tokens"] for a in attempts),
                   targets=len(g["targets"]), gpu_retries=len(attempts)-1, gpu_failed=int(call["status"] != "read"))


def summarize(plan, choices, usage, pages, sources, packet_hashes):
    before, forward, strict = {}, {}, {}
    sizes = {p: 0 for p in pages}
    require(set(pages) == set(sources) == set(packet_hashes), "different page roster")
    for p, rows in sources.items():
        ids = [r["line"] for r in rows]
        require(all(type(i) is int and i >= 0 for i in ids) and ids == sorted(set(ids)), "row order")
        page = pages[p]
        require(page["page"] == p and page["source"] == packet_hashes[p], "wrong page")
        for r in rows:
            i = r["line"]
            k = p, i
            first = (r.get("lm_text") or "").strip()
            picked = choices.get(k, dict(first=first, forward=first))
            require(first == picked["first"], "different optical reading")
            ref = (r.get("text") or "").strip()
            if r.get("approx") or not ref:
                continue
            sizes[p] += len(ref.split())
            changed = page["rows"].get(f"{i:02d}", {}).get("strict", first)
            before[k], forward[k], strict[k] = (word_edits(ref, text)["total"]
                                                for text in (first, picked["forward"], changed))
    rows, seen = [], set()
    routed = forward.copy()
    selected = set(plan["ranks"]["order_changes"][:plan["keep"]])
    for n, g in enumerate(plan["groups"]):
        p = g["page"]
        c = costs(g, pages[p]["calls"][g["index"]])
        keys = [(p, i) for i in g["targets"]]
        require(all(k in choices and k not in seen for k in keys) and len(set(keys)) == len(keys), "target mismatch")
        seen.update(keys)
        a = {k: forward[k] for k in keys if k in before}
        b = {k: strict[k] for k in a}
        if n in selected:
            routed.update(b)
        c.update(compare(a, b))
        c.update(scored_targets=len(a))
        rows.append((p, c))
    require(seen == set(choices) and len(rows) == sum(len(v["calls"]) for v in pages.values()), "coverage mismatch")
    result = total(rows, plan["keep"], plan["ranks"], usage, sum(forward.values()))
    require(result["methods"]["order_changes"]["errors"] == sum(routed.values())
            and result["full"]["errors"] == sum(strict.values()), "different direct total")
    initial = sum(before.values())
    paired = {name: difference(alternative, routed, sizes) for name, alternative in
              [("first", before), ("forward", forward), ("full", strict)]}
    return dict(first=initial, pages=len(sizes), scored=len(before), tokens=sum(sizes.values()),
                short=usage, routing=result, paired=paired, qualified=endpoints(result, initial))


def fallback_counts(plan, failed):
    """Descriptive only. Do not remove failures, replace calls or rerank the primary selection."""
    selected = set(plan["ranks"]["order_changes"][:plan["keep"]])
    counts = Counter()
    for i, g in enumerate(plan["groups"]):
        affected = g["page"] in failed
        counts.update(groups_with_failure=int(affected), selected_with_failure=int(affected and i in selected),
                      changes_under_fallback=g["order_changes"] if affected else 0,
                      changes_both_read=0 if affected else g["order_changes"])
    return dict(counts)


def evaluate(packet, out, gpu, data):
    plan = sealed(out, "plan.json", "plan.sha256")
    sealed(gpu, "frozen.json", "answers.sha256")
    with redirect_stdout(sys.stderr):
        current, choices, usage = short.rank(packet, out)
        require(current == plan, "changed ranks")
        full.run(packet, gpu, full.Client(True))
    pages = {p: decode((gpu/f"pages/p{p:03d}.json").read_bytes()) for p in short.PAGES}
    hashes = decode((packet/"sources.json").read_bytes())
    sources, packet_hashes = {}, {}
    for p, rows, sha in short.records(data):
        raw = (packet/f"pages/p{p:03d}.txt").read_bytes()
        require(sha == hashes[str(p)] and short.prepared(p, rows).encode() == raw, "changed projection")
        packet_hashes[p] = sha256(raw).hexdigest()
        sources[p] = rows
    require(set(sources) == set(pages) and len(choices) == 317 and len(plan["groups"]) == 71, "wrong panel")
    result = summarize(plan, choices, usage, pages, sources, packet_hashes)
    require((result["first"], result["scored"], result["tokens"]) == (303, 165, 1078), "wrong references")
    failed = {p for p in pages for arm in short.ARMS if
              decode((out/arm/f"pages/p{p:03d}.json").read_bytes())["status"] not in ("read", "empty")}
    return dict(result, order_diagnostic=fallback_counts(plan, failed))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "out", "gpu", "data"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, allow_nan=False))
