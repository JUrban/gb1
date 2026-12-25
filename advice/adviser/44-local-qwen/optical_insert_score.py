"""Evaluate the independent insertion search only after the paired H5 freeze."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import math

import editdistance

from collation import ARMS, WORDS, design, decision
from collation_score import score
from optical import RUNS, inserts
from optical_score import frozen, validated, require, compare, decode


def apply(words, choice):
    if choice is None:
        return words
    pos = choice["after"]
    require(type(pos) is int and 0 <= pos <= len(words) and choice["word"] in WORDS
            and math.isfinite(choice["gain"]) and choice["gain"] >= round(math.log(10), 8),
            "Invalid optical insertion")
    return words[:pos] + [choice["word"]] + words[pos:]


def evaluate(source, data, gallery, h5, out):
    # This first checks the H5 freeze, all 426 pairs and a full offline replay.
    report = score(source, data, gallery, h5)
    _, choices, refs, _ = validated(source, data, out)
    rows = frozen(out, "insert.json", source)
    words = {k: texts[0].split() for k, texts in choices.items()}
    paired = {a: set() for a in ARMS}
    for (case, _), row in zip(design(source, data), decode((h5 / "frozen.json").read_bytes()), strict=True):
        k = case["p"], case["i"]
        require(k in rows, "Different targets")
        a = row["answer"]
        if a and decision(a, len(words[k])) == "accept":
            paired[case["arm"]].add((k, a["after"], a["word"]))
    selected = set()
    counts = Counter()
    before = {k: editdistance.eval(ref, words[k]) for k, ref in refs.items()}
    require(sum(before.values()) == report["initial"] == 188, "Baseline drift")
    errors = before.copy()
    for k, row in rows.items():
        counts["alternatives"] += row["count"]
        counts["nonfinite"] += int(not row["finite"])
        require(row["count"] == len(inserts(choices[k][0])) and (row["finite"] or row["choice"] is None),
                "Inconsistent search space")
        proposal = row["choice"]
        output = apply(words[k], proposal)
        if proposal:
            selected.add((k, proposal["after"], proposal["word"]))
            counts["scored" if k in refs else "unscored"] += 1
        if k in refs:
            errors[k] = editdistance.eval(refs[k], output)
            require(abs(before[k] - errors[k]) <= 1, "Single insertion invariant")
    stats = compare(before, errors)
    require(report["floor"] <= sum(errors.values()), "Below insertion floor")
    agreement = {}
    for arm, edits in paired.items():
        common = edits & selected
        agreement[arm] = dict(qwen_accepted=len(edits), same_edit=len(common),
                              same_edit_scored=sum(k in refs for k, _, _ in common),
                              same_row=len({k for k, _, _ in edits} & {k for k, _, _ in selected}))
    return dict(word_errors=sum(errors.values()), initial=report["initial"], floor=report["floor"],
                proposals=counts, exact_agreement=agreement, vs_initial=stats, tokens=report["tokens"],
                by_run=[sum(before[k]-errors[k] for k in refs if k[0] in g) for g in RUNS],
                qualified=stats["saved"] >= 3 and stats["harmed"] < stats["helped"])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for key in ("source", "data", "gallery", "h5", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.source, args.data, args.gallery, args.h5, args.out), indent=2))
