"""Count decisions and paired abstentions on the frozen private test."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

from abstain import GROUPS, design, groups, match, render


def classify(cases, answers):
    by_probe = defaultdict(list)
    positions = defaultdict(Counter)
    counts = Counter(probes=0, right_accept=0, wrong_accept=0, neither_twice=0,
                     inconsistent=0, raw_correct=0, raw_neither=0, decisions=0)
    for case, response in zip(cases, answers, strict=True):
        choice = response["choice"]
        if choice not in ("left", "right", "neither"):
            raise ValueError("Invalid choice")
        selected = None if choice == "neither" else case[choice]
        gold = case["correct"] if case["present"] else None
        truth = "neither" if gold is None else "left" if gold == case["left"] else "right"
        positions[truth][choice] += 1
        by_probe[case["query"]].append((selected, gold, case["left"], case["right"]))
        counts.update(decisions=1, raw_correct=int(selected == gold), raw_neither=int(selected is None))
    for pair in by_probe.values():
        if len(pair) != 2 or pair[0][1:] != (pair[1][1], pair[1][3], pair[1][2]):
            raise ValueError("Expected the same probe with both orders")
        first, gold, _, _ = pair[0]
        counts["probes"] += 1
        if first != pair[1][0]:
            counts["inconsistent"] += 1
        elif first is None:
            counts["neither_twice"] += 1
        else:
            counts["right_accept" if first == gold else "wrong_accept"] += 1
    return dict(counts, positions=dict(positions))


def score(gallery, dest):
    answers = match.decode((dest / "frozen.json").read_bytes())
    cases = match.decode((dest / "private-key.json").read_bytes())
    if len(answers) != GROUPS * 24 or len({a["call"]["sha256"] for a in answers}) != len(answers):
        raise ValueError("Incomplete or repeated decisions")
    paired = defaultdict(list)
    for case, answer, expected in zip(cases, answers, design(groups(gallery)), strict=True):
        if case != dict(expected, digest=answer["digest"]):
            raise ValueError("Key mismatch")
        if case["digest"] != sha256(render(gallery, case)).hexdigest():
            raise ValueError("Image mismatch")
        paired[case["clipped"], case["present"]].append((case, answer))
    results = {}
    for clipped, name in ((False, "intact"), (True, "clipped")):
        controls = {}
        for present, condition in ((False, "absent"), (True, "present")):
            controls[condition] = classify(*zip(*paired[clipped, present]))
            if controls[condition]["probes"] != GROUPS * 3:
                raise ValueError("Unexpected number of probes")
        controls["passes"] = (controls["absent"]["wrong_accept"] <= 7
                              and controls["present"]["right_accept"] >= 100
                              and controls["present"]["wrong_accept"] <= 7)
        results[name] = controls
    return dict(results, qualified=all(c["passes"] for c in results.values()),
                tokens=sum(a["call"]["usage"]["completion_tokens"] for a in answers))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    root = parser.parse_args().out
    print(json.dumps(score(root / "gallery", root / "abstain"), indent=2))
