"""Score a frozen budget without inference. Uniform baseline by exact subset counts."""
from argparse import ArgumentParser
from collections import Counter
import json
from hashlib import sha256
from math import comb
from pathlib import Path
import tarfile

from triage import PILOT, TARGETS, design, plan, require
from qwen_local import ALIAS, PORT, VerifyCache, decode, read_one
import score
import visibility


def distribution(gains, keep):
    require(type(keep) is int and 0 <= keep <= len(gains), "invalid quota")
    counts = [Counter() for _ in range(keep+1)]
    counts[0][0] = 1
    for i, g in enumerate(gains, 1):
        for size in range(min(i, keep), 0, -1):
            for s, n in counts[size-1].items():
                counts[size][s+g] += n
    total = comb(len(gains), keep)
    require(sum(counts[keep].values()) == total, "lost subsets")
    require(sum(s*n for s, n in counts[keep].items()) * len(gains)
            == keep * sum(gains) * total, "wrong subset mean")
    return counts[keep]


def tally(groups, selected, first):
    out = Counter()
    for i in selected:
        out.update(groups[i])
    out.update(groups=len(selected), errors=first-out["saved"])
    out["seconds"] = round(out["seconds"], 3)
    return dict(out)


def evaluate_arm(folder, panel, records, refs, expected):
    by_page = {}
    seen = set()
    groups = []
    for group in panel["groups"]:
        p, index = group["page"], group["index"]
        if p not in by_page:
            by_page[p] = decode((folder / f"local/pages/p{p:03d}.json").read_bytes())["calls"]
        call = by_page[p][index]
        require(call["tag"] == group["tag"] and call["model"] == ALIAS and not call["images"],
                "different request group")
        c = Counter(prompt=call["usage"]["prompt_tokens"], generated=call["usage"]["completion_tokens"],
                    seconds=call["seconds"], targets=len(group["targets"]))
        for i in group["targets"]:
            k = p, i
            require(k not in seen and records[k]["target"], "unexpected target")
            seen.add(k)
            if k not in refs:
                continue
            b, a = (score.word_edits(refs[k], records[k][field])["total"] for field in ("first", "strict"))
            c.update(scored_targets=1, ref_tokens=len(refs[k].split()), changed=int(
                     records[k]["strict"] != records[k]["first"]), gross_gain=max(0, b-a),
                     gross_loss=max(0, a-b), saved=b-a)
        groups.append(c)
    require(seen == {k for k, r in records.items() if r["target"]} and
            sum(map(len, by_page.values())) == len(groups), "coverage mismatch")
    first = sum(score.word_edits(ref, records[k]["first"])["total"] for k, ref in refs.items())
    full = tally(groups, range(len(groups)), first)
    require((len(refs), sum(len(x.split()) for x in refs.values()), first, full["errors"],
             full["generated"]) == expected, "different full result")
    keep = panel["keep"]
    baseline = distribution([g["saved"] for g in groups], keep)
    total = sum(baseline.values())
    result = dict(first=first, full=full, subsets=total,
                  mean_saved=round(keep*full["saved"]/len(groups), 4))
    for measure, ranking in panel["ranks"].items():
        selected = tally(groups, ranking[:keep], first)
        count = sum(n for s, n in baseline.items() if s >= selected["saved"])
        result[measure] = dict(selected, at_least=count, fraction=round(count/total, 6))
    return result


def meets(data):
    for arm, result in data.items():
        d, l, full = (result[k] for k in ("disagreement", "length", "full"))
        if (d["saved"]*4 < 3*full["saved"] or d["generated"]*5 > 4*full["generated"]
                or (arm != "far" and d["saved"] < l["saved"]+2)):
            return False
    return True


def evaluate(packet, pilot, later, data):
    raw = (packet / "plan.json").read_bytes()
    require(sha256(raw).hexdigest() == (packet / "plan.sha256").read_text().split()[0], "plan seal mismatch")
    panels = decode(raw)
    roots = dict(pilot=pilot / "b2048/passes/text", near=later / "near/passes/text", far=later / "far/passes/text")
    require(panels == plan(roots["pilot"] / "pages", roots["near"] / "pages") and
            panels["continuation"] == design(roots["far"] / "pages", TARGETS), "changed selection")
    server = VerifyCache(PORT, ALIAS, reasoning_budget=2048)
    for p in PILOT:
        read_one(roots["pilot"], "text", p, server, "page")
    records, more = visibility.collect(data, pilot, later)
    with tarfile.open(score.ARCHIVE) as ar:
        refs, _, _, _ = score.archived_scores(ar)
    original = {k: v["ref"] for k, v in refs.items()}
    continuation = {(p, r["line"]): r["text"] for p in TARGETS for r in more[p]
                    if (r.get("text") or "").strip() and not r.get("approx")}
    checks = dict(pilot=(61, 420, 76, 66, 27605), near=(97, 545, 201, 188, 92281),
                  far=(97, 545, 201, 184, 100855))
    results = {}
    for arm, folder in roots.items():
        panel = panels["pilot" if arm == "pilot" else "continuation"]
        results[arm] = evaluate_arm(folder, panel, records[arm],
                                    original if arm == "pilot" else continuation, checks[arm])
    return dict(arms=results, qualified=meets(results))


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for name in ("packet", "pilot", "later", "data"):
        ap.add_argument("--"+name, type=Path, required=True)
    opt = ap.parse_args()
    print(json.dumps(evaluate(opt.packet, opt.pilot, opt.later, opt.data), indent=2))
