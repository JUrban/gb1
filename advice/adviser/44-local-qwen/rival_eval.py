"""Reconstruct the two orders and evaluate the predeclared consensus rule offline."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from rival_read import study, CONDITIONS, decode
from rival_score import key, compare, require


def orders(calls, contests, arms=CONDITIONS):
    by_id = {(r["page"], r["row"], r["condition"], r["reverse"]): r for r in calls}
    expected = {(*k, a, v) for k in contests for a in arms for v in (False, True)}
    require(len(by_id) == len(calls) and set(by_id) == expected, "Order pair missing or repeated")
    selected = {}
    stats = {}
    for arm in arms:
        selected[arm] = set()
        totals = Counter()
        for k, proposal in contests.items():
            pair = [by_id[*k, arm, rev] for rev in (False, True)]
            require(all(r["index"] == proposal["i"] for r in pair), "Substitution position changed")
            for r in pair:
                call = r["call"]
                totals["failed"] += int(not call)
                if call:
                    totals.update(prompt_tokens=call["usage"]["prompt_tokens"],
                                  completion_tokens=call["usage"]["completion_tokens"],
                                  seconds=call["seconds"])
            x, y = [r["answer"] for r in pair]
            require(x in ("draft", "rival", "unsure", "failed") and y in ("draft", "rival", "unsure", "failed"),
                    "Unknown decision")
            if "failed" in (x, y):
                totals["incomplete"] += 1
            elif x == y:
                totals["both_"+x] += 1
                if x == "rival":
                    selected[arm].add(k)
            elif "unsure" in (x, y):
                totals["one_unsure"] += 1
            else:
                totals["always_A" if x == "draft" else "always_B"] += 1
        totals["seconds"] = round(totals["seconds"], 2)
        stats[arm] = dict(totals)
    return selected, stats


def evaluate(packet, data, source, out):
    raw = (out / "frozen.json").read_bytes()
    require(sha256(raw).hexdigest() == (out / "answers.sha256").read_text().split()[0], "Not frozen")
    calls = study(packet, data, out, "replay")
    all_rows, rows, refs = key(data, source, packet)
    contests = {(r["page"], r["row"]): r["contests"][0] for r in all_rows if r["contests"]}
    require(len(contests) == 170, "Different contest support")
    chosen, stats = orders(calls, contests)
    reports = {}
    for arm in CONDITIONS:
        def choose(row):
            k = row["page"], row["row"]
            return contests[k] if k in chosen[arm] else None
        scores = compare(rows, refs, choose)
        require(scores["helped"] <= 8 and scores["harmed"] <= 33, "Outside frozen bounds")
        wins = sum(d > 0 for d in scores["saved_by_run"])
        losses = sum(d < 0 for d in scores["saved_by_run"])
        # Baselines are the pre-scored first rival and the vote rule at d8f5f4f.
        qualified = scores["errors"] <= min(188-4, 192-2) and wins > losses
        if arm == "image":
            qualified = qualified and scores["errors"] <= reports["text"]["scores"]["errors"]-2
        reports[arm] = dict(scores=scores, order=stats[arm], qualified=qualified)
    both = chosen["text"] & chosen["image"]
    return dict(arms=reports, same_change=len(both), same_change_scored=len(both & rows.keys()),
                retries=len(list((out / "retries").glob("*.json"))))


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for name in ("source", "data", "packet", "out"):
        ap.add_argument("--"+name, type=Path, required=True)
    opt = ap.parse_args()
    print(json.dumps(evaluate(opt.packet, opt.data, opt.source, opt.out), indent=2))
