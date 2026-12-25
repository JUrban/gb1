"""Verify frozen H5 input pairs, then measure insertions and the vocabulary ceiling."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import editdistance

from collation import ARMS, WORDS, decision, design, gallery, read
from editor import RUNS, project, require
from next_score import verify
from summary import compare


def best_error(ref, words):
    # The unmodified row is always allowed.
    before = editdistance.eval(ref, words)
    if before == 0:
        return 0
    for i in range(len(words)+1):
        for word in WORDS:
            if editdistance.eval(ref, words[:i] + [word] + words[i:]) < before:
                # A single insertion cannot improve Levenshtein distance by more than one.
                return before - 1
    return before


def edits(words, answer):
    if answer is None:
        return words, "failed"
    outcome = decision(answer, len(words))
    if outcome != "accept":
        return words, outcome
    i = answer["after"]
    return words[:i] + [answer["word"]] + words[i:], outcome


def score(run, data, bank, dest):
    digest = sha256((dest / "frozen.json").read_bytes()).hexdigest()
    require(digest == (dest / "answers.sha256").read_text().split()[0], "Freeze mismatch")
    require(gallery(bank) == (dest / "gallery.png").read_bytes(), "Gallery changed")
    result = read(dest, replay=True)
    words = {}
    for group in RUNS:
        words.update(project(run, group)[1])
    proposed = {arm: {} for arm in ARMS}
    for k, ((case, raw), decision_record) in enumerate(zip(design(run, data), result, strict=True)):
        require(case["prompt"] == (dest / f"{k:03d}.txt").read_text(encoding="utf-8")
                and raw == (dest / f"{k:03d}.jpg").read_bytes(), "Changed request input")
        key = case["p"], case["i"]
        arm = case["arm"]
        require(key not in proposed[arm], "Repeated row in one arm")
        proposed[arm][key] = decision_record["answer"]
    require(proposed["actual"].keys() == proposed["rotated"].keys(), "Different targets")
    raw, answers, _ = verify(run, data)
    refs = {}
    for (p, i), output in words.items():
        row = next(r for r in raw[p] if r["line"] == i)
        first = answers["near"].get((p, i), {}).get("strict", row.get("lm_text") or "").split()
        require(output == first, "Changed initial row")
        if (row.get("text") or "").strip() and not row.get("approx"):
            refs[p, i] = row["text"].split()
    before = {k: editdistance.eval(ref, words[k]) for k, ref in refs.items()}
    require((len(refs), sum(map(len, refs.values())), sum(before.values())) == (97, 545, 188),
            "Wrong comparison set")
    floor = {k: best_error(ref, words[k]) if k in proposed["actual"] else before[k]
             for k, ref in refs.items()}
    selected, errors, stats = {}, {}, {}
    for arm, predictions in proposed.items():
        selected[arm] = set()
        errors[arm] = before.copy()
        counts = {"scored": Counter(), "unscored": Counter()}
        for k, answer in predictions.items():
            value, outcome = edits(words[k], answer)
            counts["scored" if k in refs else "unscored"][outcome] += 1
            if outcome == "accept":
                selected[arm].add((k, answer["after"], answer["word"]))
            if k in refs:
                errors[arm][k] = editdistance.eval(refs[k], value)
                require(floor[k] <= errors[arm][k] <= before[k]+1, "Inconsistent single insertion")
        stats[arm] = dict(counts, word_errors=sum(errors[arm].values()),
                          vs_initial=compare(before, errors[arm]))
    paired = compare(errors["rotated"], errors["actual"])
    overlap = selected["actual"] & selected["rotated"]
    return dict(initial=sum(before.values()), floor=sum(floor.values()), rows=len(refs),
                tokens=sum(map(len, refs.values())), trials=stats, actual_vs_rotated=paired,
                agreement_all=len(overlap), agreement_scored=sum(k in refs for k, _, _ in overlap),
                qualified=(stats["actual"]["vs_initial"]["saved"] >= 5 and paired["saved"] >= 3),
                retries=len(list((dest / "retries").glob("*.json"))),
                completion_tokens=sum(d["call"]["usage"]["completion_tokens"] for d in result if d["call"]))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("source", "data", "gallery", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(score(args.source, args.data, args.gallery, args.out), indent=2))
