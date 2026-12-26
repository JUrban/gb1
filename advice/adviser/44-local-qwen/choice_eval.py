"""Recreate and evaluate both CPU choice orders after the common freeze."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import tarfile

from choice import ARMS, Client, design, run, decode, PILOT, TARGETS, require
from rank_reader import digest, inputs
from next_pages import records, prepared, excerpt
from score import word_edits, ARCHIVE, archived_scores
from summary import compare

PANELS = {"pilot": (PILOT, 61, 420, 76, 66, 27605),
          "fold0": (TARGETS, 97, 545, 201, 188, 92281)}
METHODS = ("first", *ARMS, "both")


def combine(first, forward, reverse):
    require(set(first) == set(forward) == set(reverse), "unmatched decisions")
    return {i: forward[i] if forward[i] == reverse[i] else f for i, f in first.items()}


def applications(packet, out, pages):
    result = {}
    usage = {a: Counter() for a in ARMS}
    for page in pages:
        records = {}
        for arm in ARMS:
            first, _, _ = design(packet, page, arm)
            r = decode((out / arm / f"pages/p{page:03d}.json").read_bytes())
            require((r["arm"], r["page"]) == (arm, page), "wrong answer")
            if r["status"] != "read":
                require(r["selection"] == first, "missing fallback")
            records[arm] = r["selection"]
            calls = r["failures"] + r["calls"]
            require(len(calls) in (1, 2), "missing transport receipt")
            usage[arm].update(requests=len(calls), retries=len(calls)-1, failed=int(r["status"] != "read"))
            for entry in calls:
                u = entry["usage"]
                usage[arm].update(output=u["completion_tokens"], prompt=u["prompt_tokens"])
        both = combine(first, records["forward"], records["reverse"])
        for i, text in first.items():
            result[(page, int(i))] = dict(first=text, both=both[i], **{a: records[a][i] for a in ARMS})
    return result, usage


def agreement(rows):
    return dict(rows=len(rows), same=sum(r["forward"] == r["reverse"] for r in rows),
                switches={m: sum(r[m] != r["first"] for r in rows) for m in METHODS[1:]})


def measure(choices, refs, usage, panel):
    _, n, tokens, baseline, prior, budget = PANELS[panel]
    errors = {m: {} for m in METHODS}
    sizes = 0
    for key, (first, ref) in refs.items():
        sizes += len(ref.split())
        readings = choices.get(key, dict.fromkeys(METHODS, first))
        require(readings["first"] == first, "initial reading mismatch")
        for m in METHODS:
            errors[m][key] = word_edits(ref, readings[m])["total"]
    totals = {m: sum(rows.values()) for m, rows in errors.items()}
    require((len(refs), sizes, totals["first"]) == (n, tokens, baseline), "wrong denominator")
    costs = sum(usage.values(), Counter())
    return dict(scored=n, tokens=sizes, errors=totals, targets=agreement(list(choices.values())),
                scored_targets=agreement([r for k, r in choices.items() if k in refs]),
                relative={m: compare(errors["first"], errors[m]) for m in METHODS[1:]},
                usage=usage, both_output=costs["output"], prior_output=budget,
                qualified=(totals["both"] <= min(baseline-5, prior+3) and costs["output"]*5 <= budget))


def evaluate(packet, out, data, pilot):
    require(digest(out / "frozen.json") == (out / "answers.sha256").read_text().split()[0],
            "choice answers changed")
    run(packet, out, Client(True))
    answers = {k: applications(packet, out, p[0]) for k, p in PANELS.items()}
    require([len(answers[k][0]) for k in ("pilot", "fold0")] == [76, 213], "wrong target count")
    refs = references(packet, data, pilot)
    result = {panel: measure(answers[panel][0], ref, answers[panel][1], panel) for panel, ref in refs.items()}
    return dict(panels=result, qualified=all(v["qualified"] for v in result.values()))


def references(packet, data, pilot):
    source = {p: rows for p, rows, _ in inputs(pilot / "readings")}
    source.update({p: rows for p, rows, _ in records(data)})
    for p in [*PILOT, *TARGETS]:
        original = (packet / f"pages/p{p:03d}.txt").read_text(encoding="utf-8")
        require(original == prepared(p, source[p]), "page mismatch")
        if p in TARGETS:
            extra = (packet / f"continuations/p{p:03d}.txt").read_text(encoding="utf-8")
            require(extra == excerpt(source[p+1]), "continuation mismatch")
    with tarfile.open(ARCHIVE) as ar:
        refs, _, _, _ = archived_scores(ar)
    original = {k: (v["first"], v["ref"]) for k, v in refs.items()}
    more = {(p, r["line"]): (r.get("lm_text") or "", r["text"]) for p in TARGETS
            for r in source[p] if (r.get("text") or "").strip() and not r.get("approx")}
    return dict(pilot=original, fold0=more)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("packet", "out", "data", "pilot"):
        parser.add_argument("--"+name, type=Path, required=True)
    a = parser.parse_args()
    print(json.dumps(evaluate(a.packet, a.out, a.data, a.pilot), indent=2))
