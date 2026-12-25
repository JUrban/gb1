"""Offline mixture of unchanged original Qwen replies under frozen group rankings."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import tarfile

from selective_choice import CONTROLS, PANELS, plan, sealed, require, decode
import choice_eval as ce
from triage_eval import distribution
import triage
from qwen_local import ALIAS, PORT, VerifyCache, read_one
from summary import compare
import score
import visibility


def controls(results):
    totals = {m: sum(r["methods"][m]["errors"] for r in results.values())
              for m in ("order_changes", *CONTROLS)}
    passes = all(r["qualified"] for r in results.values())
    return dict(panels=results, errors=totals, qualified=passes and
                totals["order_changes"]+2 <= min(totals[m] for m in CONTROLS))


def qualify(policy, full, n, k):
    return (policy["saved"] >= 2 and policy["errors"] <= full["errors"]+2
            and 100*policy["generated"] <= 65*full["generated"]
            and policy["saved"]*n > k*full["saved"])


def total(groups, quota, ranks, usage, base):
    """Include selection calls, keeping skipped strict calls completely out of the cost."""
    n = len(groups)
    require(0 < quota < n and set(ranks) == {"order_changes", *CONTROLS}, "unexpected policies")
    def count(indices, cpu):
        c, pages = Counter(), Counter()
        for i in indices:
            page, info = groups[i]
            pages[page] += info["saved"]
            c.update(info)
        c.update(full_calls=len(indices), short_calls=cpu["requests"], generated=cpu["output"],
                 prompt=cpu["prompt"], better_pages=sum(v > 0 for v in pages.values()),
                 worse_pages=sum(v < 0 for v in pages.values()))
        return dict(c, errors=base-c["saved"])
    full = count(range(n), Counter())
    subsets = distribution([g["saved"] for _, g in groups], quota)
    num = sum(subsets.values())
    results = {}
    for method, rank in ranks.items():
        require(sorted(rank) == list(range(n)), "not a permutation")
        cpu = usage["forward"].copy()
        if method == "order_changes":
            cpu.update(usage["reverse"])
        c = count(rank[:quota], cpu)
        tail = sum(number for saved, number in subsets.items() if saved >= c["saved"])
        results[method] = dict(c, uniform_at_least=tail, fraction=round(tail/num, 6))
    return dict(full=full, methods=results, forward_errors=base, forward_cost=usage["forward"],
                uniform_mean_errors=round(base-full["saved"]*quota/n, 5), subsets=num,
                qualified=qualify(results["order_changes"], full, n, quota))


def panel(name, groups, records, choices, refs, folder, usage):
    expected = ce.PANELS[name]
    rows = []
    calls = {}
    seen = set()
    for g in groups["groups"]:
        p = g["page"]
        if p not in calls:
            calls[p] = decode((folder/f"local/pages/p{p:03d}.json").read_bytes())["calls"]
        call = calls[p][g["index"]]
        require(call["tag"] == g["tag"] and call["model"] == ALIAS and call["images"] == 0,
                "different original request")
        c = Counter(generated=call["usage"]["completion_tokens"], prompt=call["usage"]["prompt_tokens"],
                    targets=len(g["targets"]))
        before, after = {}, {}
        for i in g["targets"]:
            k = p, i
            require(k not in seen and records[k]["target"] and
                    choices[k]["first"] == records[k]["first"], "wrong target")
            seen.add(k)
            if k in refs:
                before[k] = score.word_edits(refs[k], choices[k]["forward"])["total"]
                after[k] = score.word_edits(refs[k], records[k]["strict"])["total"]
        c.update(compare(before, after))
        c.update(scored_targets=len(before))
        rows.append((p, c))
    require(seen == set(choices) == {k for k, r in records.items() if r["target"]}, "missing targets")
    require(sum(len(x) for x in calls.values()) == len(rows), "missing group")
    base = sum(score.word_edits(r, choices[k]["forward"] if k in choices else records[k]["first"])["total"]
               for k, r in refs.items())
    result = total(rows, groups["keep"], groups["ranks"], usage, base)
    require((len(refs), sum(len(x.split()) for x in refs.values()), result["full"]["errors"],
             result["full"]["generated"]) == (expected[1], expected[2], expected[4], expected[5]),
            "changed scoring panel")
    return result


def evaluate(packet, choice, grouping, selection, data, pilot, later):
    panels = sealed(selection, "plan.json", "plan.sha256")
    require(panels == plan(packet, choice, grouping), "different ranks")
    roots = {"pilot": pilot/"b2048/passes/text", "fold0": later/"near/passes/text"}
    require(triage.plan(roots["pilot"]/"pages", roots["fold0"]/"pages") ==
            sealed(grouping, "plan.json", "plan.sha256"), "different grouping")
    with redirect_stdout(sys.stderr):
        short = ce.evaluate(packet, choice, data, pilot)
        require(short == decode((choice/"counts.json").read_bytes()), "different choice results")
        verifier = VerifyCache(PORT, ALIAS, reasoning_budget=2048)
        for p in ce.PILOT:
            read_one(roots["pilot"], "text", p, verifier, "page")
        original, more = visibility.collect(data, pilot, later)
    with tarfile.open(score.ARCHIVE) as ar:
        refs, _, _, _ = score.archived_scores(ar)
    keys = dict(pilot={k: v["ref"] for k, v in refs.items()},
                fold0={(p, r["line"]): r["text"] for p in ce.TARGETS for r in more[p]
                       if (r.get("text") or "").strip() and not r.get("approx")})
    results = {}
    for name, arm in (("pilot", "pilot"), ("fold0", "near")):
        choices, usage = ce.applications(packet, choice, PANELS[name][1])
        results[name] = panel(name, panels[name], original[arm], choices, keys[name], roots[name], usage)
        require(results[name]["forward_errors"] == short["panels"][name]["errors"]["forward"],
                "different initial decisions")
    return controls(results)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "choice", "grouping", "selection", "data", "pilot", "later"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2))
