"""Retrospective checks of both frozen vision trials using source spellings as the key."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import json
from pathlib import Path


def load(path):
    return json.loads(path.read_bytes())


def replies(root):
    cases = load(root / "private-key.json")
    responses = load(root / "frozen.json")
    for case, response in zip(cases, responses, strict=True):
        if case["digest"] != response["digest"]:
            raise ValueError("Answer and sheet do not match")
        yield case, response["choice"]


def compare(run):
    labels = {file: w for w, names in load(run / "gallery/index.json").items() for file in names}
    counts = defaultdict(list)
    for case, decision in replies(run / "single"):
        counts[case["query"], case["example"]].append(decision)
    panels = defaultdict(list)
    for case, decision in replies(run / "abstain"):
        if not case["clipped"]:
            pair = tuple(sorted((case["left"], case["right"])))
            panels[case["query"], pair].append(case[decision] if decision != "neither" else None)
    if len(counts) != 432 or len(panels) != 288 or any(len(x) != 2 for x in [*counts.values(), *panels.values()]):
        raise ValueError("Incomplete pairing")
    bins = {name: [0, 0, 0] for name in ("match", "other")}
    for (q, e), votes in counts.items():
        bins["match" if labels[q] == labels[e] else "other"][votes.count("same")] += 1
    rules = defaultdict(Counter)
    for (q, pair), votes in panels.items():
        available = any(labels[q] == labels[e] for e in pair)
        supported = [e for e in pair if counts[q, e].count("same") == 2]
        if len(supported) != 1:
            continue
        e, = supported
        column = "absent_false" if not available else ("correct" if labels[q] == labels[e] else "wrong")
        for rule, take in (("single", True), ("panel_once", e in votes),
                           ("no_neither", None not in votes), ("panel_twice", votes.count(e) == 2)):
            if take:
                rules[rule][column] += 1
    return dict(same_votes=bins, unique_support=rules)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    print(json.dumps(compare(parser.parse_args().out), indent=2))
