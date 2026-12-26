"""Check frozen proposals against explicit operations in the later collation."""

import json
import re
from collections import Counter, defaultdict

import drafts74 as d


def decisions():
    """Read the TSV directly. An insertion after a word is not a judgment on that word."""
    result = defaultdict(list)
    for n, path in d.files().items():
        for line in path.read_text().splitlines():
            fields = line.strip("\n").split("\t")
            if len(fields) < 5 or not re.fullmatch(r"r\d+", fields[0]):
                continue
            row, op, where, text, cert = (x.strip() for x in fields[:5])
            if (
                op in ("new", "insert", "move")
                or int(float(re.sub("[^0-9.]", "", cert) or 0)) < 60
            ):
                continue
            assert op in {"valid", "keep", "replace", "formula", "struck", "delete"}
            nums = list(map(int, re.findall(r"\d+", where)))
            start = nums[0]
            end = max(nums[:2])
            if op == "replace" and (
                start != end or not re.fullmatch("[a-zäöü]+", d.norm(text))
            ):
                op = "complex"
            for k in range(start, end + 1):
                result[n, int(row[1:]), k].append((op, d.norm(text)))
    return result


def classify(ops, word):
    if not ops:
        return "unjudged"
    if len(ops) > 1:
        return "multiple"
    [(op, value)] = ops
    return (
        ("proposed_replacement" if word == value else "different_replacement")
        if op == "replace"
        else op
    )


def run():
    live, drafts = d.split(d.read())
    predictions = {}
    for method in d.METHODS:
        groups = d.local(d.candidates(live, drafts, method))
        predictions[method] = d.predict(groups, drafts)
    later = decisions()
    control = Counter(classify(later.get(q.addr), live[q]) for q in live)
    control["replacement_preserves_form"] = control.pop("proposed_replacement")
    control["replacement_changes_form"] = control.pop("different_replacement")
    result = {"all_live_centres": control, "proposals": {}}
    for label, props in predictions.items():
        result["proposals"][label] = {}
        for same in (True, False):
            result["proposals"][label]["agrees" if same else "differs"] = Counter(
                classify(later.get(q.addr), w)
                for q, w in props.items()
                if (w == live[q]) == same
            )
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
