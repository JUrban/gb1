"""Exact within-prompt permutations for H15c after sealed replay."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from itertools import combinations
from math import comb
from pathlib import Path
import io
import json

from h15c import ARMS, PLANS, digest, decode, stratum, study
from h15_eval import unit_key, bind, inspect, require, paired

DISPUTED = {(120, 3), (11, 8)}


def histogram(choices, a):
    """One equally weighted outcome for every possible set of a A-label positions."""
    n = len(choices)
    require(0 <= a <= n <= 6, "Unexpected group size")
    require(all(v in ("A", "B", "other", "unresolved") for v in choices), "Unmerged choice")
    baseline = choices.count("B")
    delta = [int(c == "A") - int(c == "B") for c in choices]
    result = Counter(baseline+sum(delta[i] for i in selected) for selected in combinations(range(n), a))
    require(result.total() == comb(n, a), "Assignment count")
    return result


def multiply(x, y):
    result = Counter()
    for a, u in x.items():
        for b, v in y.items():
            result[a+b] += u*v
    return result


def permutation(rows, arm):
    groups = defaultdict(list)
    for r in rows:
        groups[r["stratum"]].append(r)
    count = Counter({0: 1})
    mixed = 0
    observed = 0
    for g in groups.values():
        na = sum(r["truth"] == "A" for r in g)
        if 0 < na < len(g):
            mixed += len(g)
        observed += sum(r["choices"][arm] == r["truth"] for r in g)
        count = multiply(count, histogram([r["choices"][arm] for r in g], na))
    require(observed in count, "Impossible observed result")
    total = count.total()
    tail = sum(v for hits, v in count.items() if hits >= observed)
    return dict(correct=observed, expected=sum(k*v for k, v in count.items())/total, rows=len(rows),
                mixed_rows=mixed, groups=len(groups), assignments=total, tail_count=tail,
                p=tail/total if len(count) > 1 else None, distribution=dict(count))


def stats(rows):
    results = {}
    for arm in ARMS:
        margin = permutation(rows, arm)
        counts = inspect(rows, arm)
        require(margin["correct"] == counts["correct"], "Hit totals")
        results[arm] = dict(counts, conditional=margin)
    return dict(results, gains=paired(rows, "guide", "bare"))


def rule(clean, single):
    trial = clean["guide"]
    h = trial["conditional"]
    coverage = trial["letters"] >= 33
    accurate = trial["letters"] > 0 and 100*trial["correct"] >= 85*trial["letters"]
    associated = h["p"] is not None and 20*h["tail_count"] <= h["assignments"]
    retain = clean["gains"]["net"] >= 2 and all(r["guide"]["wrong"] <= r["bare"]["wrong"]
                                                for r in (clean, single))
    return dict(coverage=coverage, accuracy=accurate, associated=associated,
                advance=coverage and accurate and associated, retain_examples=retain)


def attach(plan, qs, key):
    rows, _ = unit_key(plan, qs, key)
    omit = {(k["q"], k["row"]) for k in key if (k["page"], k["line"]) in DISPUTED}
    if plan == "original":
        require(len(omit) == 2, "Check disputed row numbering")
    for r in rows:
        _, number, i = r["address"]
        r["stratum"] = stratum(number, qs[number-1]["rows"][i-1])
        r["omit"] = plan == "original" and (number, f"x{i:02}") in omit
    return rows


def evaluate(packet, out, private):
    seal = (out / "answers.sha256").read_text().split()[0]
    require(digest((out / "frozen.json").read_bytes()) == seal, "Not sealed")
    with redirect_stdout(io.StringIO()):
        answers = study(packet, out, "replay")
    require(len(answers) == 264 and digest((out / "frozen.json").read_bytes()) == seal, "Incomplete replay")
    questions = decode((packet / "questions.json").read_bytes())
    panels = {}
    for plan, size in PLANS.items():
        key = decode((private / (plan+".json")).read_bytes())
        panels[plan] = attach(plan, questions[plan], key)
        require(len(panels[plan]) == size, "Panel length")
    repeats = bind(panels, answers, ARMS)
    clean = stats([r for r in panels["original"] if not r["omit"]])
    single = stats(panels["single"])
    return dict(original=stats(panels["original"]), clean=clean, single=single,
                rule=rule(clean, single), repeated=repeats)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("packet", "out", "private"):
        p.add_argument("--"+name, type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, sort_keys=True))
