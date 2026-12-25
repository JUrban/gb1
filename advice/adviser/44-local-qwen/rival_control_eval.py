"""Offline evaluation after both seals and complete request replays."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import editdistance

import rival_control as control
import rival_read as original
from rival_eval import orders
from rival_score import change, compare, key, require


def paired(rows, refs, contests, left, right):
    counts = Counter()
    for k, row in rows.items():
        first = row["words"]
        effect = 0
        if (k in left) != (k in right):
            second = change(first, contests[k])
            delta = editdistance.eval(first, refs[k]) - editdistance.eval(second, refs[k])
            require(abs(delta) <= 1, "not a single substitution")
            effect = delta if k in left else -delta
        counts.update(wins=int(effect > 0), losses=int(effect < 0), tied=int(not effect))
    return dict(counts, savings=counts["wins"]-counts["losses"], same_changes=len(left & right),
                different_changes=len(left ^ right), different_scored=len((left ^ right) & rows.keys()))


def rule(own, wrong):
    by_run = [a-b for a, b in zip(own["saved_by_run"], wrong["saved_by_run"], strict=True)]
    diff = wrong["errors"]-own["errors"]
    require(diff == sum(by_run), "unbalanced physical runs")
    success = own["errors"] <= 184 and diff >= 2 and sum(x > 0 for x in by_run) > sum(x < 0 for x in by_run)
    return dict(savings_by_run=by_run, qualified=success)


def verify_seal(folder):
    digest = sha256((folder / "frozen.json").read_bytes()).hexdigest()
    require(digest == (folder / "answers.sha256").read_text().split()[0], "unsealed output")


def evaluate(packet, data, source, prior, out):
    verify_seal(out)
    verify_seal(prior)
    fresh = control.study(packet, out, "replay")
    old = original.study(packet, data, prior, "replay")
    all_rows, rows, refs = key(data, source, packet)
    contests = {(r["page"], r["row"]): r["contests"][0] for r in all_rows if r["contests"]}
    require(len(contests) == 170, "changed contest set")
    selected, stats = orders(fresh, contests, control.ARMS)
    previous, _ = orders(old, contests)
    selected["original"] = previous["image"]
    scores = {}
    for arm, chosen in selected.items():
        def pick(row):
            k = row["page"], row["row"]
            return contests[k] if k in chosen else None
        scores[arm] = compare(rows, refs, pick)
    require(scores["original"]["errors"] == 184 and scores["original"]["changed"] == 6,
            "original image arm not reproduced")
    against = {}
    for other in ("rotated", "original"):
        result = paired(rows, refs, contests, selected["image"], selected[other])
        require(result["savings"] == scores[other]["errors"] - scores["image"]["errors"],
                "inconsistent direct comparison")
        against[other] = result

    def by_order(calls):
        return {(r["page"], r["row"], r["reverse"]): r["answer"]
                for r in calls if r["condition"] == "image"}

    before, after = by_order(old), by_order(fresh)
    identical = len(contests) - against["original"]["different_changes"]
    return dict(scores=scores, orders=stats, correct_vs=against,
                decision=rule(scores["image"], scores["rotated"]),
                same_as_original=identical, stable=identical >= 160,
                changed_picks=sum(before[k] != after[k] for k in before),
                retries=len(list((out / "retries").glob("*.json"))))


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for name in ("source", "data", "packet", "prior", "out"):
        ap.add_argument("--"+name, type=Path, required=True)
    opt = ap.parse_args()
    print(json.dumps(evaluate(opt.packet, opt.data, opt.source, opt.prior, opt.out), indent=2))
